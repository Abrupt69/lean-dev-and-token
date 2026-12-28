# Les outils en détail, et les gains mesurés

À lire pour une option, un code rendu ou une limite. Les chemins partent du dossier `scripts/`.

## Les scripts
Python 3.8 ou plus, sans dépendance, essayés sous Linux seulement. `--help` donne toutes les options. La commande vient après `--`.

| Script | Usage | À savoir |
|---|---|---|
| `ou-passe-le-temps.py` | `SOURCES... [--jours N ou --depuis HEURES] [--essais EXPR] [--regle "nom=EXPR"] [--longues N]` ou `--note F.tsv -- CMD` | Lecture seule, sauf `--note` qui lance la commande et rend son code. « Dort ou attend » : avec `--note` seulement, pas sous Windows. La sortie montre des commandes : la relire avant de la partager. |
| `deja-bon.py` | `NOM [--dep CHEMIN]... [--exclut MOTIF] [--env NOM] [--attendu FINI] [--interdit ERREUR] [--perime HEURES] [--exact] [--tout] -- CMD` | `--tout` (ou `TOUT=1`) rejoue tout : pour la livraison. Textes cherchés à la lettre près, majuscules comprises. Ne voit ni base, ni réseau, ni heure. Au-delà de 20 Mo, taille et date seulement, sauf `--exact`. |
| `file-places.py` | `[--groupe NOM] [--places N] [--libre MO] [--ecart S] [--ressource NOM] [--seul] [--patience S] [--duree S] [--dossier D] -- CMD` ou `--etat` | Code 75 : jamais partie. Code 124 : arrêtée. Pas de Windows sans WSL. |
| `poids.py` | `mesure NOM -- CMD` ou `combien NOM [--reserve MO] [--jeu]` ou `garde MO [--reserve MO] [--minutes N] -- CMD` | Mémoire : la plus haute des 10 dernières fois + 20 %. Durée : la moyenne. Garde 2000 Mo pour la personne. Code 1 : pas la place. Linux seulement. Pas encore branché sur `file-places.py`. |
| `devis.py` | `CARNET.jsonl --duree MIN [--tokens M] [--genre G] [--takt M] [--prix P] [--transcriptions DOSSIER] [--json]` ou `CARNET.jsonl --bilan` ou `CARNET.jsonl --projet [--prix P] [--kwh P]` | Lecture seule. Une ligne par tâche : `nom`, `debut`, `fin`, `idee` (première estimation en minutes, jamais retouchée), et si possible `refus`, `idee_tokens`, `tokens`, `genre`, `devis`. `atelier/une-tache.py` l'écrit tout seul. Une pause compte dans le temps réel. `--bilan` : en avance, à l'heure (à 10 % près) ou en retard, et coût prévu contre réel. Sous 5 tâches, confiance faible. Code 1 : au-dessus du takt. Code 2 : aucun passé, donc aucun devis. |
| `plusieurs.py` | `[-j N] [--libre MO] [--duree S] [--attendu FINI] [--interdit ERREUR] [--stop] [--nettoie] [--journaux D] LISTE.txt` ou `-- "cmd 1" "cmd 2"` | Liste : `nom :: commande` par ligne. Donne `ESSAI_PLACE` et `ESSAI_DOSSIER` à chacun. Code 0 si toutes ont réussi. |
| `avant-apres.py` | `--avant CMD --apres CMD [--passages N] [--chauffe N] [--prepare CMD] [--sortie-identique] [--produit-avant C --produit-apres C] [--lancements N --minutes M] [--journal F]` ou `--durees-avant F --durees-apres F` | Code 0 : plus rapide. 1 : pas prouvé. 3 : résultat différent ou pas comparable. 4 : une commande a échoué. |
| `cout-par-tache.py` | `TACHES.jsonl DOSSIER_DE_TRANSCRIPTIONS... [--reprise "B=A"] [--json]` | Lecture seule. Une ligne par tâche : `nom`, `debut`, `fin`, et `abandon` ou `reprise_de`. Donne aussi le taux de rebut et la part de tâches bonnes du premier coup. Compte aussi un travail étranger fait à la même heure : donner le dossier du projet seulement. Code 2 : pas de réponse possible. |
| `ou-partent-les-tokens.py` | `./DOSSIER_DE_TRANSCRIPTIONS... [--jours 7] [--json]` | Lecture seule. Relu ou écrit, agents ou session principale, par jour. Dit où ça part, pas si c'était utile. |
| `ce-qui-reste.py` | `[DOSSIER_GIT] [--jours 30] [--ext .py,.ts] [--sans MOTIF] [--json]` | Lecture seule. Lignes écrites, encore là ou écrasées depuis. Ne voit pas ce qui est refait avant d'être enregistré. |
| `vieilles-sorties.py` | `DOSSIERS... [--jours 7] [--gros 8000] [--json]` | Lecture seule. Estimation : 1 jeton = 3,5 caractères, images non comptées. Code 2 : rien à compter. |
| `memoire-perdue.py` | `DOSSIERS... [--jours N] [--json]` | Lecture seule. Sans `--jours` : toute l'histoire. Compte le contexte réécrit au lieu d'être relu. Tarif public du modèle, écrit en dur : à revoir si la grille change. Code 2 : rien à compter. |
| `antiseche.py` | `cherche "QUESTION" [-n N]`, `verifie REPONSE.md`, `etat`, `nouvelle NOM --source S`, et `[--fiches DOSSIER]... [--en]` | Compare le texte cité à la fiche, pas à la source d'origine. Code 1 : rien trouvé, preuve fausse ou fiche à refaire. Code 2 : aucune fiche. Code 3 : aucune preuve citée. Une ligne avec « supposé » ou « calculé » n'est pas jugée sur ses chiffres. |
| `verifie.py` | sans option, ou un nom d'outil | Contrôle les dix autres. À lancer sur une nouvelle machine ou après avoir touché un script. |


## Gains réels, sur un jeu Godot qui charge une ville
Médianes, mêmes résultats d'essai des deux côtés. Mesurés par l'auteur de chaque partie, avant de tout réunir ; la dernière ligne, sur la version réunie. Le gain réel sera relevé à la fin du développement. Un autre projet gagnera plus ou moins : mesurer, ne pas promettre ces chiffres.

| Quoi | Avant | Après | Passages | Matériel, date |
|---|---|---|---|---|
| Ouvrir une ville entière, sans image : données calculées gardées sur disque | 13,2 s | 3,2 s | 3 | portable 6 cœurs, 24/12/2026 |
| Ouvrir seulement le morceau utile, sans ce qui ne sert qu'à l'œil | 14,3 s | 0,96 s | 3 | portable 6 cœurs, 24/12/2026 |
| Le plus court essai du joueur : décor vide au lieu de la ville | 16,4 s | 3,3 s | 3 | portable 6 cœurs, 24/12/2026 |
| Trois essais : une seule ouverture au lieu de trois, départ allégé | 62,7 s | 11,1 s | 3 | fixe 4 cœurs, 24/12/2026 |
| Un essai de porte, décor vide au lieu du village : **aucun gain** | 13,9 s | 14,0 s | 3 | portable 6 cœurs, 24/12/2026 |
| 13 essais courants du jeu, somme de leurs durées, départ allégé | 298 s | 173 s | 1 | portable 6 cœurs, 24/12/2026 |
