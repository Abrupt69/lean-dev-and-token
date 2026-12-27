# Les erreurs déjà payées

Elles nous ont coûté du temps ou des tokens. Lire avant un gros chantier : deux minutes, pour ne pas les payer une deuxième fois. « Pas mesuré » veut dire que le coût est ressenti, pas prouvé.

| L'erreur | Ce qu'elle a coûté | Faire plutôt |
|---|---|---|
| **Trop de sessions ouvertes** : jusqu'à cinq sur chacune des deux machines | pas mesuré ; travaux en double, décisions qui se croisent | une tâche ouverte à la fois ; en parallèle, seulement ce qui ne touche à rien de commun |
| **Des copies du projet partout** | pas mesuré ; correction faite dans une copie, absente de l'autre | une seule copie de référence ; une copie de travail se jette dès que son lot est entré |
| **Des centaines d'agents** : 678 en une semaine | environ 83 % de la dépense sur quatre jours | seul par défaut ; un agent seulement pour un travail indépendant et court |
| **Des agents qui attendent un essai** | 28 % du coût, en contexte payé deux fois | l'agent finit, un programme attend, la session principale lit le résultat |
| **Une attente qui se cherche elle-même** (`pgrep -f` trouve sa propre ligne) | une commande oubliée quatre jours | attendre un numéro de processus ; passer en revue les attentes de plus d'une heure |
| **Des essais en avance ou en retard sur le programme** | 12 à 20 minutes d'attente par passage | un essai change avec ce qu'il surveille ; une erreur au démarrage l'arrête tout de suite |
| **Un essai bon tout seul, faux dans l'ensemble** | une sauvegarde bonne à 51 contrôles qui ne démarrait pas en vrai | un passage dans le vrai lieu avant de livrer |
| **La série complète après chaque retouche** | des heures par version | en cascade, puis la série une fois |
| **Une session neuve qui attend un clic** | le travail arrêté tant que la personne n'est pas là | dix minutes, puis continuer dans la session en cours |
| **Comparer deux chiffres qui n'ont pas la même règle** | une hausse de 30 % qui serait passée pour une baisse de 5 % ; deux quotas mélangés | même barème, même compte, recompter les deux |
| **Une version qui accueille toutes les idées** | elle ne finit jamais | petites versions fermées ; les idées vont dans une file |
| **Un essai lourd lancé sans regarder la mémoire** | la machine figée 25 minutes, journal à l'appui | `poids.py garde` ; ne dire « la machine est libre » qu'une fois tout fini |

**La leçon commune** : presque toutes étaient déjà connues ou écrites quelque part. Une règle écrite ne suffit pas. Quand la même erreur revient, il faut un programme qui la bloque ([methodes.md](methodes.md)).
