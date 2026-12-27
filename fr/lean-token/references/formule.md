# La formule du coût

Le token est l'**unité**, comme le mètre ou le kilowattheure. Les prix relatifs sont les **coefficients** : lu 1, mis en cache **w**, relu du cache **r**, écrit 5. D'après la [grille publique d'Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) (27/12/2026) : w = 1,25 pour un cache de 5 minutes, 2 pour une heure ; r = 0,05 sur Opus 5.6 et Sonnet 5.6, de 0,025 à 0,1 sur les autres. À relire si la grille change. Un token n'a de sens que pour un même modèle : chacun découpe le texte à sa façon.

## 1. Une session
Une session de **n** réponses part avec un bagage de **B** tokens et grossit de **a** tokens par réponse. Le modèle écrit **S** tokens en tout.

**C = w [B + (n − 1) a] + r [(n − 1) B + a (n − 1)(n − 2) / 2] + 5 S**

Le terme en n² est la boule de neige : deux fois plus de réponses, quatre fois plus de relecture de ce qui s'est ajouté.

## 2. La bonne longueur
Repartir coûte B, continuer coûte de plus en plus. Le minimum par réponse est à :

**n* = √(2 (w − r)(B − a) / (r a))**, soit sur Opus 5.6 environ √(48 B / a) avec un cache de 5 minutes, √(78 B / a) avec une heure

C'est la forme de la quantité économique de commande, connue dans l'industrie depuis 1913. Exemple : B = 160 000, a = 3 650, cache d'une heure : n* = 58 réponses. La courbe est plate autour du minimum : ne pas couper une tâche en deux pour ça.

## 3. Une attente
Un cache dure un temps limité. Chez nous : 5 minutes pour les agents, 1 heure pour la session principale. Chaque attente plus longue ajoute :

**(w − r) × le contexte du moment**, soit 1,20 fois avec un cache de 5 minutes et 1,95 fois avec une heure, sur Opus 5.6

Un agent de 150 000 tokens qui attend 6 minutes repaie donc l'équivalent de 180 000 tokens, sans rien produire.

## 4. Le rendement du token
Sur le modèle du taux de rendement synthétique des ateliers : trois taux, multipliés, donnent un seul pourcentage.

**Rendement = M × L × Q** et **coût utile = Rendement × coût total**

| Taux | Question | Calcul |
|---|---|---|
| **M**, mémoire | A-t-on repayé du contexte après une attente ? | (coût − surcoût des attentes) ÷ coût |
| **L**, longueur | Les sessions sont-elles trop longues ou trop courtes ? | coût à la bonne longueur ÷ coût sans les attentes |
| **Q**, qualité | Le travail est-il resté bon ? | 1 − taux de rebut |

Le coût d'une tâche restée bonne devient **K = coût utile ÷ (Rendement × tâches bonnes)**. À 50 % de rendement, chaque tâche coûte deux fois son coût utile.

Chez nous : **M = 71 %**, mesuré. **L ≈ 95 à 98 %**, estimé. **Q : pas encore mesuré.** Le rendement ne dépasse donc pas 70 % environ. Exemple fictif : avec 10 % de rebut, il serait de 0,71 × 0,97 × 0,90 = **62 %**.

**Avant d'acheter une deuxième machine.** Une machine à 50 % de TRS ne suffit plus : on en achète souvent une autre, alors que passer de 50 à 75 % donne moitié plus de production. Avec une IA, la tentation est d'ajouter des agents. Passer M de 71 à 90 % donnerait environ 27 % de travail en plus avec le même budget, si le reste ne change pas et si les tokens sont bien ce qui limite. C'est un calcul, pas un résultat. Et une machine de plus, c'est aussi ses pannes et ses rebuts : un agent coûte son départ (55 000 tokens chez nous), une consigne à comprendre et un résultat à contrôler. Deux agents bons à 90 %, indépendants, ne réussissent ensemble que dans 81 % des cas.

Limite : le rendement ne voit pas une tâche inutile mais bien faite. La question « fallait-il la lancer ? » reste humaine. Et on ne compare que des mesures faites avec les mêmes prix et le même modèle.

## Ce que ça donne sur nos sessions
Une semaine, deux machines, sessions d'au moins 10 réponses. B, a, n et S sont relevés dans chaque session : la formule **explique** le coût, elle ne l'a pas prédit d'avance.

| Sessions | Nombre | Écart total entre formule et réel |
|---|---|---|
| Principales, machine 1 / machine 2 | 197 / 170 | +1,5 % / +1,9 % |
| Agents, machine 1 / machine 2 | 422 / 447 | **−38 % / −47 %** |

L'écart des agents a montré ce qui manquait : le point 3. Sur la même semaine, `memoire-perdue.py` trouve **36 et 44 % du coût des agents** repayés après une attente, contre 2 à 3 % pour les sessions principales. En tout, **environ 28 % de la dépense**. Sur 2 114 réponses d'agents sans cache, 2 025 suivent une attente de 5 à 60 minutes.

C'était une semaine chargée en agents. Sur tout l'historique d'une des deux machines, du 14 septembre au 27 décembre 2026, plusieurs projets confondus, la part repayée est de **19 %**.

*Corrigé le 27 décembre : les premiers chiffres (22 % repayés, 31 réponses) supposaient une relecture à 0,1 pour tous les modèles et un seul prix de mise en cache.*

## Faire
1. Un agent **lance un long essai et rend la main**. Un programme attend, puis réveille la session principale. **Jamais le même agent** : après 5 minutes, son cache a expiré et il repaie tout son contexte. Si l'essai rate, un agent neuf reçoit une consigne courte avec les lignes en erreur.
2. Attente certaine de plus de 5 minutes : finir l'agent avec une fiche courte, en relancer un neuf ensuite s'il le faut.
3. Vérifier chez soi la durée du cache : le tableau de `memoire-perdue.py` montre après quelle attente il se perd.
