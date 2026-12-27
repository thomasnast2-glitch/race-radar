# Passation — RACE//RADAR

Dernière mise à jour : 27 décembre 2026, Europe/Paris.

## Maintenance ciblée du 27 décembre
- Faux Cross : Meeting Sprint Haies + Poids, Obernai, 03/01/2027. Le calendrier FFA indique Salle puis la famille générique « Meeting - Course - Cross » ; confirmation par https://large.athle.fr/meeting-indoor-sprint-haies-poids/. La discipline en tête de cellule prime sur la famille : Running vers Route/Trail/Nature, Cross vers Cross, autres disciplines écartées.
- Fiche déplacée vers excluded_events.json avec son ID d'origine `ffa-c08898ccd3bc`, aucun autre événement modifié. ID déjà présent dans .ifttt_seen.json, mémoire d'alertes conservée, aucun renvoi demandé.
- Régression hors réseau couvrant Salle, Stade, Running Route/Trail, Cross et famille sans discipline. CI complète réussie : [52172105438](https://github.com/thomasnast2-glitch/race-radar/actions/runs/52172105438). [PR n°9](https://github.com/thomasnast2-glitch/race-radar/pull/9) fusionnée (`25ee3d9`). [Running/Pages](https://github.com/thomasnast2-glitch/race-radar/actions/runs/52172310887) réussi. Contrôle du JSON main après collecte : 154 → 153 fiches brutes (une seule exclusion, aucun nouvel ID), l'ID archivé reste présent et la mémoire IFTTT est strictement inchangée. L'outil de consultation web ne permet pas de relire le JSON public ; la réussite de la publication Pages est confirmée par le workflow.

## Audit ciblé du 23 décembre — corrections publiées

- Contrôle GitHub : les 20 dernières exécutions du 20 au 22 décembre ont toutes réussi (Running, Cyclo, HYROX et IFTTT). Le site public charge les trois catalogues (153 fiches Running brutes, 9 HYROX, 16 Cyclo avant la correction). Les deux sondes FFA indisponibles restent affichées ; pas de contournement de robots.txt.
- Anomalie reproduite : les Foulées du Schiebenberg étaient affichées les 10 et 24 avril 2027. La [fiche fédérale officielle](https://www.athle.fr/competitions/les-foulees-du-schiebenberg/350813) du CAP Dinsheim confirme le **24 avril 2027** et les formats 5/10/20 km. Correction de la fiche canonique `v27-5245edf198a1`, source et date dans le registre officiel ; fiche `aec-5bcd18ebc4dc` conservée comme alias `duplicate_of` (aucun ID supprimé). Favoris et statuts anciens résolus vers la fiche canonique sans réécriture au chargement ; les divergences de dates exactes jusqu'à 21 jours pour le même nom/lieu/année vont en revue, non en fusion automatique. Les sources secondaires ne modifient pas les distances de la fiche officielle.
- Données officielles supplémentaires : Corrida de Kientzheim 3,3/6,9 km (le relais Schangala demeure distinct et ses 6,9 km sont totaux équipe) ; Petit Ballon 12/23/42/53 km ; Ekiden Strasbourg classé Route, distances individuelles des relayeurs 5/7,195/10/15 km, totaux équipe explicités et non utilisés pour le filtre individuel. Sources organisateurs : https://www.csl-neuf-brisach-athletisme.fr/Evenements/Corrida_Jean_Ritzenthaler.php ; https://www.trailpetitballon.fr/programme/ ; https://ekidenstrasbourg.eu/lepreuve/. Aucun nouvel identifiant ni inscription.
- Interface : distinguer la date de modification des données du dernier contrôle (Cyclo affichait « vérifiées au 26/11 » malgré le contrôle du 22/12). Un échec de lecture Running/HYROX ne masque pas une rubrique Cyclo fonctionnelle ; le message d'erreur persiste à la navigation et permet de réessayer. Le calendrier se réactualise dès le chargement Cyclo. Les distances absentes affichent « Distance à confirmer » au lieu de « km » vide.
- Tests ciblés locaux, sans réseau ni notifications : 5 scénarios JS et 3 scénarios Python réussis. CI complète réussie : [51302395049](https://github.com/thomasnast2-glitch/race-radar/actions/runs/51302395049), avec les suites Python/JS et navigateur. [PR n°8](https://github.com/thomasnast2-glitch/race-radar/pull/8) fusionnée (`d31cc28`) ; [Running/Pages](https://github.com/thomasnast2-glitch/race-radar/actions/runs/51303092058) et notifications du 23 décembre réussies. Recette sur le site public après rechargement : 152 fiches Running actives, 9 HYROX, 16 Cyclo. Schiebenberg : une seule fiche au 24/04 (5/10/20 km) ; Petit Ballon : 12/23/42/53 km ; Corrida 2026 : 3,3/6,9 km ; Ekiden : 5/7,195/10/15 km individuels et détail équipe ; Cyclo affiche bien « données mises à jour le 26 novembre · dernier contrôle : 22 décembre ». Les deux éditions Corrida restent distinctes.
- Aucune fréquence de collecte ni destination d'alerte modifiée, aucun historique des alertes effacé. La réception réelle sur le téléphone ne peut pas être garantie par l'état GitHub. Les communes hors sélection manuelle et les sources secondaires limitées ne sont pas ajoutées sans validation de périmètre.

## Audit et corrections locales du 16 décembre

Voir [AUDIT.md](AUDIT.md) pour les journaux et la portée de l'audit.
Les échecs Running des 1er et 5 décembre viennent d'une erreur 500 et d'un timeout
FFA : le collecteur interrompait alors toutes les autres sources. Il réessaie
maintenant les pannes temporaires (trois tentatives au maximum) puis continue
avec un rapport FFA indisponible, visible dans l'état du radar. Les courses
existantes restent conservées ; les sources complémentaires peuvent importer.

Les trois workflows de collecte/publication récupèrent explicitement `main`
pour limiter les conflits sur les rapports lors des relances historiques.
Node 22 est installé explicitement dans le workflow Running.
Validation : 26 tests Python sous tests/, 16 à la racine (certains communs),
15 tests JavaScript et 11 scénarios navigateur réussis. Six nouvelles régressions
couvrent les pannes FFA et la poursuite de la collecte, sans réseau ni alerte réelle.

Les modifications antérieures présentes dans le dossier ont été conservées.
Au terme de cet audit initial, ces corrections étaient locales, sans déploiement.
Intégration et publication ensuite autorisées. Démarrer une nouvelle exécution
Actions ; une ancienne exécution conserve sa version historique du workflow.

## Publication des corrections et conservation de la file

La [PR n°5](https://github.com/thomasnast2-glitch/race-radar/pull/5) est fusionnée.
[Running](https://github.com/thomasnast2-glitch/race-radar/actions/runs/49757828415) et
[HYROX](https://github.com/thomasnast2-glitch/race-radar/actions/runs/49757828038) ont réussi,
publication comprise. Cyclo a été annulée avant démarrage par le groupe commun.
Ajout de `queue: max` dans les trois workflows Pages pour conserver plusieurs
exécutions en attente, avec une seule publication active. Après intégration,
suivre les trois nouvelles exécutions jusqu'au succès et relire le site public.

## Disponibilité des artefacts Pages

La [PR n°6](https://github.com/thomasnast2-glitch/race-radar/pull/6) est fusionnée : les trois
collectes ont pu démarrer sans annulation dans la file. La publication Cyclo a
ensuite vu zéro artefact après l'upload, puis deux artefacts homonymes à la relance.
Ajout d'un nom par exécution/tentative et d'une vérification bornée de visibilité
via l'API GitHub avant les trois déploiements Pages. Après intégration, vérifier
la publication des trois rubriques et les rapports publics.

## Évolution publiée : badges, favoris et calendrier

Branche : `codex/reliability-favorite-status-month-calendar`, issue de
`2098526c905276fe6f447f11cc6152b90be5595c`. La [PR n°4](https://github.com/thomasnast2-glitch/race-radar/pull/4) a été validée par l’utilisateur et fusionnée.
La [publication Pages](https://github.com/thomasnast2-glitch/race-radar/actions/runs/45026842319)
et le [workflow IFTTT](https://github.com/thomasnast2-glitch/race-radar/actions/runs/45026898349)
ont réussi. La recette du site public à 1280 et 390 pixels a confirmé les badges,
la persistance des statuts, la navigation mensuelle et les fiches, sans erreur
JavaScript ni débordement horizontal. Elle utilise des sessions isolées des favoris
personnels. Les sections suivantes conservent aussi l’historique des corrections précédentes.

- Ajout de `planner-model.js`, `planner.js` et `planner.css`, raccordés à l'interface
  et aux fiches existantes. Les badges exigent une source explicitement officielle,
  une URL et une date de vérification réelle, non future. Les autres courses restent
  « À confirmer », même si leur calendrier secondaire dit « confirmée ».
- Les trois statuts personnels des favoris sont stockés séparément. Les anciens
  identifiants, y compris ceux qui ne figurent plus dans les données, restent intacts.
  Un statut ne réalise aucune inscription et ne déclenche aucune notification.
- Calendrier toutes disciplines avec sélection des favoris, navigation mensuelle,
  intervalles sur plusieurs jours et liste séparée des dates incertaines. Sur mobile,
  les jours avec événements deviennent une liste. Les filtres des cartes sont indépendants.
- La fermeture des fiches restitue le focus même après un ajout aux favoris qui
  reconstruit les éléments du calendrier. Les sélecteurs sont inclus dans le cycle clavier.
- Validation locale : 36 passages Python (20 sous tests/, 16 racine), 15 tests
  unitaires JavaScript et 11 scénarios navigateur. Certains tests Python sont communs
  aux deux emplacements. Contrôles visuels aux largeurs 1280, 390 et 320 pixels.
- Aucun changement aux données, collecteurs, tarifs ou notifications IFTTT.
  Le workflow Pages prend en compte les trois nouveaux fichiers ; le script de test
  navigateur découvre les deux fichiers `*.browser.cjs`.

Limites : favoris/statuts limités au navigateur ; aucune synchronisation entre appareils.
Une vérification officielle reste historique et ne prouve pas la disponibilité actuelle
des inscriptions. Les dates incertaines ne sont jamais placées sur un jour grâce à `sort`.

## État vérifié

La version principale est publiée sur https://thomasnast2-glitch.github.io/race-radar/. Les tests GitHub, la dernière publication Pages et le dernier passage IFTTT ont réussi. Les données servies ont été relues après publication : aucun des six meetings hors périmètre, sept fiches vérifiées auprès des organisateurs, zéro conflit de dates en attente. Le semi-marathon de Colmar affiche 21,1 km séparément du 10 km et du marathon.

- Corrections principales : https://github.com/thomasnast2-glitch/race-radar/pull/2
- Réparation des distances héritées : https://github.com/thomasnast2-glitch/race-radar/pull/3
- Dernière recette complète : https://github.com/thomasnast2-glitch/race-radar/actions/runs/45013270373
- Publication vérifiée : https://github.com/thomasnast2-glitch/race-radar/actions/runs/45013448934
- Notifications : https://github.com/thomasnast2-glitch/race-radar/actions/runs/45013519635

## Ce qui a été fait et pourquoi

1. Récupération des sources et de l'historique du dépôt existant dans le dossier local du projet, auparavant vide, afin de reprendre le bon système. La branche locale main suit origin/main ; les versions de travail précédentes restent disponibles dans l'historique.
2. Exclusion des meetings de perche, lancers et salle classés à tort Cross ; six anciennes fiches sont archivées dans excluded_events.json. Objectif : conserver un calendrier running/trail/cross cohérent.
3. Correction de l'indicateur Running et des compteurs : les collectes dégradées et les conflits de dates restent visibles même si le workflow ou la veille des liens réussit. Un rapport sans source accessible n'est plus considéré sain.
4. Résolution des cinq conflits à partir des organisateurs : Grand Ballon sur deux jours, courses de Molsheim séparées par date et distance, Celtes et Pèlerins conservés comme deux courses distinctes. Les IDs existants sont conservés pour les favoris et la mémoire des alertes.
5. Ajout d'official_events.json, réappliqué avant les imports secondaires pour protéger les dates et distances vérifiées. La fiche du Grand Ballon précise les distances par jour.
6. Réparation des distances d'anciens regroupements : un format nommé explicitement, comme un semi-marathon, récupère sa liste propre au lieu de conserver les distances des autres formats.
7. Vérifications : 20 passages Python sous tests/, 16 passages Python racine, 10 tests JavaScript et 6 tests navigateur. Certains tests Python sont communs aux deux emplacements. Les envois sont simulés dans les tests ; les workflows réels ont ensuite été suivis jusqu'au succès.

## Ce qui reste à faire

- Rétablir une couverture FFA complémentaire si une source exploitable et autorisée est disponible. La collecte mensuelle ne découvre pas de lien exploitable ; la sonde saisonnière est bloquée par robots.txt. Ces limites sont affichées et ne doivent pas être masquées.
- Recontrôler périodiquement les pages organisateurs référencées dans official_events.json : ce registre contient des vérifications datées, pas une garantie que l'organisateur ne changera jamais son programme.
- Lorsqu'une course paraît suspecte, vérifier le format exact, la ville, la date et la source avant correction. Conserver les identifiants lorsque l'événement reste le même.
- Conserver une note de passation à jour à chaque fin de session : travail réalisé, motivation, prochaines étapes et incertitudes.

## Points incertains et limites

- La couverture des calendriers n'est pas exhaustive ; 4 contrôles de collecte sur 6 étaient disponibles lors du dernier contrôle, avec 2/2 sources de veille des liens accessibles.
- Les dates issues de calendriers secondaires ne constituent pas toutes une confirmation de l'organisateur. Une date de course ne prouve jamais une inscription disponible ; HYROX exige une validation officielle de la catégorie exacte, notamment Doubles Pro.
- Le succès du workflow IFTTT prouve son exécution, pas la réception sur le téléphone. Une coupure après réception du webhook peut empêcher une garantie d'envoi exactement une fois.
- Les fichiers YAML à la racine sont historiques. Les workflows actifs sont uniquement sous .github/workflows/.

## Reprise technique

Lire README.md et ce fichier, actualiser main sans écraser de modifications locales, examiner les dernières exécutions et reproduire le défaut avant modification. Utiliser les tests existants et compléter uniquement les scénarios de régression nécessaires. Après publication, attendre les workflows puis relire les données du site. Éviter toute intervention simultanée de deux agents sur les mêmes fichiers. Ne pas exposer ni remplacer les secrets ou les destinataires de notifications.
