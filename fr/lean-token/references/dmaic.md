# DMAIC : réduire les tokens gaspillés, sur n'importe quel projet

Le DMAIC est la démarche du lean six sigma : définir, mesurer, analyser, améliorer, contrôler. On fait le tour complet, sur **un seul** gaspillage, puis on recommence.

| Étape | La question | Ce qu'on fait | On passe à la suite quand |
|---|---|---|---|
| **D**éfinir | Qu'est-ce qui coûte sans avancer ? | Une phrase, un chiffre visé, une date. Dire ce qui ne doit pas baisser : la qualité, les essais. | La phrase tient sans le mot « IA ». |
| **M**esurer | Où partent les tokens ? | Les trois compteurs ci-dessous, avant de toucher à quoi que ce soit. | On a un « avant » daté. |
| **A**nalyser | Pourquoi ? | [Cinq pourquoi](methodes.md) sur le plus gros poste, une preuve à chacun. Arriver à une règle absente ou non tenue, pas à une personne. | La cause explique le chiffre, et on sait ce qui prouverait qu'elle est fausse. |
| **I**nnover, améliorer | Quel est le plus petit changement ? | **Un seul** changement, de préférence un programme qui dit oui ou non. | Au moins cinq tâches de taille semblable faites avec. |
| **C**ontrôler | Est-ce que ça tient ? | Mêmes compteurs, mêmes réglages. Ça aide : on le verrouille. Sinon : on l'enlève et on l'écrit. | Le gain tient à la version suivante. |

## Mesurer : trois compteurs
```bash
cd ~/.claude/projects
python3 SCRIPTS/ou-partent-les-tokens.py ./NOM-DU-PROJET --jours 7
python3 SCRIPTS/ce-qui-reste.py /chemin/du/projet --jours 30
python3 SCRIPTS/cout-par-tache.py --help
```
`SCRIPTS` est le dossier `scripts/` du skill. Écrire `./` devant le nom : ces dossiers commencent souvent par un tiret, pris sinon pour une option.

| Compteur | Dit | Ne dit pas |
|---|---|---|
| `ou-partent-les-tokens.py` | relu ou écrit, agents ou session principale, jour par jour | si c'était utile |
| `ce-qui-reste.py` | lignes écrites, encore là ou écrasées : le rebut | ce qui a été refait avant d'être enregistré |
| `cout-par-tache.py` | coût d'une tâche restée bonne, reprises comprises, et taux de rebut | rien sans un journal des tâches |

## Analyser : du chiffre à la piste
| On voit | Piste | Premier changement à essayer |
|---|---|---|
| Presque tout est relu, peu est écrit | sessions trop longues, projet relu à chaque fois | une session par tâche, qui repart d'une **fiche courte** (voir plus bas) |
| Les agents font l'essentiel du coût | travail découpé trop fin, chacun redécouvre | seul par défaut, moins d'agents, mieux informés |
| Le coût d'un agent monte de jour en jour | missions qui grossissent | une mission, une question, une limite |
| Beaucoup de lignes écrasées au même endroit | demande floue, deux copies, goût pas encore fixé | décider sur une maquette avant de construire |
| Tâches reprises | essai qui ne voit pas le défaut | écrire l'essai d'abord, retour après deux échecs |

Une piste n'est pas une cause : la vérifier sur deux ou trois tâches réelles.

## Trois sortes de tokens
- **Utile** : il change le résultat.
- **Nécessaire** : il ne change rien, mais il protège. Un essai, une sauvegarde, une relecture avant de livrer. On le rend moins cher, on ne le supprime pas.
- **Gaspillé** : il ne change ni la décision, ni la qualité, ni ce qu'on garde pour la suite.

Un travail écrasé n'est pas toujours gaspillé. S'il a appris quelque chose qui a servi, il est à sa place. S'il a été refait parce que la demande était floue ou l'essai aveugle, c'est du rebut.

## Le taux de rebut
**Taux de rebut = coût des tâches abandonnées et des reprises ÷ coût de toutes les tâches.** `cout-par-tache.py` le donne, avec la part de tâches bonnes du premier coup.

| Palier | Objectif |
|---|---|
| Départ | mesurer, sans juger |
| Puis | 10 % au plus |
| Puis | 5 % au plus |
| Rythme de croisière | 2 % au plus |

Ces paliers sont un choix, pas une norme. On passe au suivant quand le palier tient sur les vingt dernières tâches : avec moins, un seul raté fait tout bouger.
- **C'est du rebut** : un défaut livré puis réparé, un travail refait parce que la demande était mal comprise, un essai qui n'avait rien vu, un travail en double.
- **Ce n'en est pas** : la personne change d'avis après avoir vu, une maquette faite pour choisir, un essai prévu pour apprendre. C'est une nouvelle tâche.
- **Chaque rebut a sa cause écrite** en une ligne, et devient un essai ou une règle de plus.
- **Piège** : un objectif donne envie de cacher les reprises, ou de ne plus rien tenter. Celui qui a fait le travail ne décide pas seul que ce n'est pas une reprise.
- À ne pas confondre avec le contexte relu : c'est un autre poste, il se réduit autrement (reprise légère, moins d'agents, moins d'allers-retours).

## Cinq indicateurs, pas plus
| Indicateur | Question | D'où il vient | Sens voulu |
|---|---|---|---|
| Coût par tâche restée bonne | Combien coûte un vrai résultat ? | `cout-par-tache.py` | baisse |
| Taux de rebut | Combien pour refaire ou jeter ? | `cout-par-tache.py` | baisse |
| Bon du premier coup | Combien passent sans reprise ? | `cout-par-tache.py` | monte |
| Contexte relu | Combien pour reprendre le dossier ? | `ou-partent-les-tokens.py` | baisse, sans viser zéro |
| Défauts bloquants après livraison | Est-ce qu'on casse ? | compté à la main, à chaque version | zéro |

On les lit **ensemble**, une fois par version. Un coût qui baisse pendant que les défauts montent n'est pas un gain. Noter à côté le **nombre de tâches finies** : moins de tâches ouvertes raccourcit les délais, mais peut baisser le débit.

## Avant de lancer, à chaque fois
1. Est-ce à faire maintenant ?
2. Est-ce déjà fait ailleurs ?
3. Une autre tâche est-elle ouverte ?
4. Comment saura-t-on que c'est bon ?

Une réponse manque : on ne lance pas.

## Ce qu'on a vu sur cinq projets
Mesuré le 27/12/2026 sur les transcriptions gardées, même personne, périodes et tailles différentes. Calculé avec les anciens rapports de prix (mise en cache 1,25, relecture 0,1), pas refait depuis.

| Projet | Jours actifs | Contexte chargé ou relu | Dû aux agents | Lignes écrasées |
|---|---|---|---|---|
| A | 29 | 92 % | 82 % | 7 % |
| B | 20 | 96 % | 89 % | 22 % |
| C | 9 | 86 % | 71 % | 4 % |
| D | 9 | 81 % | 38 % | pas mesuré |
| E | 8 | 84 % | 64 % | 3 % |

- **Partout, l'essentiel part à charger et relire**, pas à écrire. Ce n'est donc pas propre à un projet.
- **Le code écrasé est minoritaire.** Réduire le rebut est utile, mais ce n'est pas le plus gros poste ici.
- Lignes comptées sur 120 jours pour A, B et C. Pour E, deux jours d'historique seulement : son 3 % est provisoire.
- Le contexte relu n'est pas tout du gaspillage : une IA doit lire pour comprendre. Relire deux fois un même fichier inchangé ne coûte presque rien ici (lectures par commande non vues).

## Prouver : la mesure, la récidive, le B/C
Dans cet ordre. Une mesure fausse rend tout le reste faux.
1. **Valider la mesure (R&R)** : mêmes traces, même barème, deux calculs, puis une autre personne ou une autre machine. Les tokens doivent tomber juste. « Resté bon ou refait » est un jugement : le faire deux fois, sans voir la première réponse. Vu chez nous : la même version valait 2,45 M puis 1,79 M, parce que le barème avait changé.
2. **Écrire avant ce qui donnerait tort**, avec les seuils.
3. **Taux de récidive** = leçons dont le défaut est revenu ÷ leçons mises à l'épreuve. Il dit si on apprend. S'il ne baisse pas, les règles sont écrites mais pas suivies : il faut un programme.
4. **B/C** = tokens économisés ÷ tokens dépensés par la méthode (lecture, fiches, contrôles, mesures, reprises qu'elle cause). Au-dessus de 1 : remboursé. Le donner avec le gain net et la taille du projet.
5. **Avec et sans**, sur les mêmes tâches, une vingtaine au moins, comparées par paires (Wilcoxon). Sans ce témoin, on décrit, on ne conclut pas. Une boîte à moustaches montre ce que la moyenne cache : les quelques tâches qui explosent. Un R² dit que deux choses vont ensemble, pas que l'une cause l'autre.

**Pas encore mesuré chez nous** : le B/C, la récidive et l'essai avec et sans.

## La reprise légère
Mesuré le 27/12/2026 sur une semaine et deux machines : après un résumé automatique, une session repart avec environ 125 000 tokens. Couper une session à 200 000 n'économise alors que 2 % par calcul. Avec une reprise à 60 000, ce serait 15 %. **C'est le poids du redémarrage qui compte, pas le fait de couper.**
- **Quand** : entre deux tâches sans lien. Pas au milieu d'une tâche.
- **Comment** : une session neuve, avec une fiche d'une page. But, décisions prises, fichiers et lignes utiles, ce qui est prouvé, ce qui reste à faire. Rien de l'historique.
- **Piège** : une décision oubliée coûte une reprise. La personne relit la fiche, ou la session neuve redit le but et les interdits avant de commencer.
- **Pas encore prouvé chez nous** : l'effet réel, à qualité égale, se mesure au coût par tâche.

## Ce que disent les études
| Étude | Résultat | Ce qu'on en fait | Prudence |
|---|---|---|---|
| Vartziotis et al., arXiv 2611.20873 | 94,8 % des tokens sont des relectures ; une session neuve par tâche baisserait l'énergie estimée d'environ 60 % | reprise légère | un seul ingénieur, énergie modélisée |
| Sjøberg, ESEM 2018 | plus de 8 000 travaux, cinq équipes : moins d'en-cours va avec des délais plus courts, mais une productivité plus faible | compter aussi les tâches finies ; garder en parallèle ce qui ne se gêne pas | une seule entreprise, des humains, résumé lu |
| Weinberger et Hozez, arXiv 2607.12161 | 38 % de tokens d'outils en moins, facture 6,8 % plus haute | juger au coût par tâche réussie | résumé lu |
| Guégain et al., 2026 | un modèle sur téléphone est en moyenne trois fois moins efficace que sur un serveur | déplacer vers la machine locale les **calculs simples**, pas le modèle pour économiser l'énergie | téléphones, résumé lu |
