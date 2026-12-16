# Audit Race Radar — 16 décembre 2026

## Résultat

Bilan initial : correction locale de la panne récurrente de la mise à jour Running et du risque
de conflit lors des relances historiques. Aucun déploiement de ces corrections
n'avait été effectué au terme de cet audit initial. Les modifications présentes avant la session
(calendrier, favoris, fiches et tests associés) ont été conservées.

## Constats confirmés par les journaux GitHub

| Priorité | Problème | Traitement |
| --- | --- | --- |
| Haute | Une indisponibilité FFA interrompt le collecteur avant les sources complémentaires et empêche la publication des rapports. | Corrigé : trois tentatives au maximum sur les erreurs réseau temporaires, puis poursuite avec un rapport FFA `unavailable`. |
| Haute | Une relance historique HYROX repart d'un ancien commit et rencontre des conflits sur les rapports générés. | Corrigé pour les prochaines versions des workflows : checkout explicite du `main` courant dans les trois workflows de collecte/publication. |
| Moyenne | La publication Cyclo a échoué lors de la lecture des métadonnées de l'artefact Pages. | Incident externe observé ; l'upload avait réussi. Les exécutions suivantes réussissent. Aucune modification du code sur la seule base de cet incident. |
| Faible | La version Node du workflow Running dépend de l'image du runner. | Version 22 explicitement installée avant les tests JavaScript. |

Éléments vérifiés :

- [Échec Running du 5 décembre, en 46 secondes](https://github.com/thomasnast2-glitch/race-radar/actions/runs/47530724727) : délai réseau FFA dépassé, puis sortie 1 du collecteur.
- [Échec Running du 1er décembre](https://github.com/thomasnast2-glitch/race-radar/actions/runs/46774821191) : FFA HTTP 500, même arrêt prématuré.
- [Échec HYROX, deuxième tentative](https://github.com/thomasnast2-glitch/race-radar/actions/runs/48422570015) : conflit de rebase dans `hyrox_watch.json` après récupération d'un ancien commit.
- [Échec Pages Cyclo du 7 décembre](https://github.com/thomasnast2-glitch/race-radar/actions/runs/47908637463) : échec de récupération des métadonnées de l'artefact, après upload réussi.
- [Exécution Running du 16 décembre](https://github.com/thomasnast2-glitch/race-radar/actions/runs/49691829238) : déjà réussie avant application des corrections locales. La panne FFA est intermittente.

La capture ne contient pas d'identifiant d'exécution : le passage du 5 décembre
correspond à sa durée et à son nom, sans permettre une identification certaine.

## Comportement après correction

Les erreurs HTTP 408/500/502/503/504 et les erreurs réseau sont réessayées deux
fois, avec des attentes de 1 puis 2 secondes. Une page non reconnue ou un refus
d'accès ne sont pas réessayés. Le collecteur garde les courses existantes,
continue les sources complémentaires et écrit les rapports habituels.
Le statut FFA, son erreur et ses compteurs restent dans `collectionStatus` ;
le tableau de bord existant affiche donc une collecte dégradée même si le
workflow réussit. La date de contenu `asOf` n'avance pas si aucune course change.
Le mode `--dry-run` conserve son absence d'écriture.

Le checkout de `main` empêche les nouveaux workflows de retraiter un ancien état
du dépôt. Relancer une ancienne exécution qui embarque encore l'ancien YAML
ne lui ajoute pas cette correction : utiliser une nouvelle exécution après
intégration des fichiers modifiés.

## Validation locale

- 26 tests Python sous `tests/`, dont 6 nouvelles régressions : HTTP 500 puis
  récupération, timeout persistant, HTTP 403, HTML non reconnu, conservation des
  données/rapports, import secondaire malgré la panne et simulation sans écriture.
  Les deux cas 403 et HTML partagent un test avec sous-cas.
- 16 tests Python à la racine, dont des cas déjà présents sous `tests/`.
- 15 tests unitaires JavaScript.
- 11 scénarios navigateur Chrome, avec largeurs 1280, 390 et 320 pixels :
  filtres, fiches, tarifs, favoris, statuts et calendrier.
- Notifications simulées ; aucun envoi IFTTT réel déclenché par les tests.

Les dépendances Python de vérification ont été installées dans un dossier
temporaire. Les tests navigateur ont utilisé le Playwright du runtime et un
Chrome isolé, sans installation npm supplémentaire dans le projet.

## Publication et file de publication commune

La [PR n°5](https://github.com/thomasnast2-glitch/race-radar/pull/5) a été fusionnée.
La [mise à jour Running](https://github.com/thomasnast2-glitch/race-radar/actions/runs/49757828415)
et la [veille HYROX](https://github.com/thomasnast2-glitch/race-radar/actions/runs/49757828038)
ont réussi, publication Pages comprise.

La [veille Cyclo annulée](https://github.com/thomasnast2-glitch/race-radar/actions/runs/49757828024)
a révélé un autre défaut : le groupe commun conserve une seule exécution en
attente par défaut et remplace les précédentes, même avec
`cancel-in-progress: false`. Les trois workflows ajoutent donc `queue: max`
pour conserver leurs exécutions en attente tout en publiant une seule à la fois.
Cette option est décrite dans la [documentation GitHub](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).

## Visibilité des artefacts Pages et relances

La [PR n°6](https://github.com/thomasnast2-glitch/race-radar/pull/6) corrige la file et a permis
aux trois collectes de démarrer. Les publications Running et HYROX ont réussi.
La [collecte Cyclo](https://github.com/thomasnast2-glitch/race-radar/actions/runs/49758626677)
a enregistré ses données, mais la publication a vu zéro artefact immédiatement
après l'upload. La relance en a vu deux sous le même nom.

Les trois workflows utilisent maintenant un nom contenant l'identifiant de
l'exécution et le numéro de tentative. Une étape vérifie la visibilité de cet
artefact via l'API GitHub, au maximum dix fois espacées de deux secondes, avant
le déploiement. L'échec reste explicite si l'artefact demeure indisponible.
Le droit `actions: read` permet uniquement cette lecture des métadonnées.

## Limites et suite

Les pannes des sites sources et du service Pages restent possibles. Le succès
technique de la publication ne garantit ni une collecte exhaustive ni des places
disponibles. L'audit ne reconfirme pas les dates de chaque organisateur.
Le suivi des nouvelles exécutions après intégration confirme la publication et
l'absence d'annulation des collectes placées dans la file commune.
