"""Régressions des pannes FFA observées dans GitHub Actions, sans réseau."""
import copy
import io
import json
import os
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import collect_events as collector


class CollectionResilienceTest(unittest.TestCase):
    TODAY = date(2026, 12, 16)
    HTML = ('<table><tr><td>9 janvier 2027</td><td>Cross de Colmar</td>'
            '<td>Colmar 068 - G-E</td><td>Cross</td></tr></table>')

    def test_transient_500_is_retried_and_success_is_reported(self):
        error = HTTPError(collector.SOURCE, 500, 'Internal Server Error', {}, None)
        with patch.object(collector, 'fetch', side_effect=[error, self.HTML]) as fetch, \
                patch.object(collector.time, 'sleep') as sleep:
            events, report = collector.collect_primary_ffa(self.TODAY)
        self.assertEqual(fetch.call_count, 2)
        sleep.assert_called_once_with(1)
        self.assertEqual(report['status'], 'ok')
        self.assertEqual(report['rows'], 1)
        self.assertEqual(len(events), 1)
        self.assertNotIn('error', report)

    def test_timeout_retries_are_bounded_and_failure_stays_visible(self):
        with patch.object(collector, 'fetch', side_effect=TimeoutError('timed out')) as fetch, \
                patch.object(collector.time, 'sleep') as sleep:
            events, report = collector.collect_primary_ffa(self.TODAY)
        self.assertEqual(fetch.call_count, 3)
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(events, [])
        self.assertEqual(report['status'], 'unavailable')
        self.assertIn('timed out', report['error'])

    def test_access_denied_and_unrecognized_html_are_not_retried(self):
        for result in (HTTPError(collector.SOURCE, 403, 'Forbidden', {}, None), '<html>Maintenance</html>'):
            with self.subTest(result=result), \
                    patch.object(collector, 'fetch') as fetch, \
                    patch.object(collector.time, 'sleep') as sleep:
                if isinstance(result, Exception):
                    fetch.side_effect = result
                else:
                    fetch.return_value = result
                events, report = collector.collect_primary_ffa(self.TODAY)
                fetch.assert_called_once()
                sleep.assert_not_called()
                self.assertEqual(events, [])
                self.assertEqual(report['status'], 'unavailable')

    def run_offline_collection(self, dry_run=False, secondary_available=False):
        original = {'running': [{'id': 'old', 'name': 'Course conservée', 'city': 'Colmar',
                                 'date': '2027-02-01', 'dist': [10]}],
                    'hyrox': [{'id': 'h1', 'name': 'HYROX conservé'}], 'asOf': '2026-11-01'}
        month_report = {'status': 'unavailable', 'read': 0, 'discovered': 0}
        season_report = {'status': 'unavailable', 'source': 'https://example.org/ffa'}
        alsace_report = {'status': 'unavailable', 'pagesOk': 0}
        secondary = {'id': 'new-secondary', 'name': 'Trail de Strasbourg', 'city': 'Strasbourg',
                     'date': '2027-03-01', 'end': '2027-03-01', 'dist': [20], 'kind': 'Trail',
                     'source': 'https://example.org/calendar', 'zone': 'nord'}
        if secondary_available:
            alsace_report.update(status='ok', pagesOk=1)
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
            stack.enter_context(patch('sys.argv', ['collect_events.py'] + (['--dry-run'] if dry_run else [])))
            previous = Path.cwd()
            os.chdir(tmp)
            stack.callback(os.chdir, previous)
            data = Path('events.json')
            data.write_text(json.dumps(original), encoding='utf-8')
            before = data.read_bytes()
            stack.enter_context(patch.object(collector, 'fetch', side_effect=TimeoutError('timed out')))
            stack.enter_context(patch.object(collector.time, 'sleep'))
            for name, result in {
                'apply_official_events': 0,
                'collect_ffa_months': ([], month_report),
                'probe_ffa_season': ([], season_report),
                'collect_alsace': ([secondary] if secondary_available else [], alsace_report),
                'watch_official': [],
                'extract_official_candidates': [],
                'merge_verified_2027': (0, 0, []),
                'official_corpo_candidates': ([], {'status': 'unavailable'}),
            }.items():
                stack.enter_context(patch.object(collector, name, return_value=copy.deepcopy(result)))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(collector.main(), 0)
            saved = json.loads(data.read_text(encoding='utf-8'))
            self.assertEqual(saved['running'][0], original['running'][0])
            self.assertEqual(saved['hyrox'], original['hyrox'])
            if secondary_available and not dry_run:
                self.assertEqual(len(saved['running']), 2)
                self.assertEqual(saved['running'][1]['name'], secondary['name'])
            else:
                self.assertEqual(saved['running'], original['running'])
                self.assertEqual(saved['asOf'], original['asOf'])
            if dry_run:
                self.assertEqual(data.read_bytes(), before)
                self.assertFalse(Path('source_watch.json').exists())
                self.assertFalse(Path('review_candidates.json').exists())
            else:
                self.assertEqual(saved['collectionStatus'][0]['status'], 'unavailable')
                self.assertEqual(saved['collectionSummary']['sourcesOk'], 2 if secondary_available else 1)
                self.assertTrue(Path('source_watch.json').exists())
                self.assertTrue(Path('review_candidates.json').exists())

    def test_complete_outage_preserves_courses_and_writes_degraded_reports(self):
        self.run_offline_collection()

    def test_dry_run_during_outage_writes_nothing(self):
        self.run_offline_collection(dry_run=True)

    def test_secondary_source_still_imports_when_ffa_is_down(self):
        self.run_offline_collection(secondary_available=True)


if __name__ == '__main__':
    unittest.main()
