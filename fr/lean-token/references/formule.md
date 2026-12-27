# La formule du coût

Le token est l'**unité**, comme le mètre ou le kilowattheure. Les prix relatifs sont les **coefficients** : lu 1, mis en cache 1,25, relu du cache 0,1, écrit 5 (supposés, à adapter au modèle). Un token n'a de sens que pour un même modèle : chacun découpe le texte à sa façon.

## 1. Une session
Une session de **n** réponses part avec un bagage de **B** tokens et grossit de **a** tokens par réponse. Le modèle écrit **S** tokens en tout.

**C = 1,25 [B + (n − 1) a] + 0,1 [(n − 1) B + a (n − 1)(n − 2) / 2] + 5 S**

Le terme en n² est la boule de neige : deux fois plus de réponses, quatre fois plus de relecture de ce qui s'est ajouté.

## 2. La bonne longueur
Repartir coûte B, continuer coûte de plus en plus. Le minimum par réponse est à :

**n* = √(23 (B − a) / a)**, soit environ √(23 B / a)

C'est la forme de la quantité économique de commande, connue dans l'industrie depuis 1913. Exemple : B = 160 000, a = 3 650, n* = 31 réponses. La courbe est plate autour du minimum : ne pas couper une tâche en deux pour ça.

## 3. Une attente
Un cache dure un temps limité. Chez nous : 5 minutes pour les agents, 1 heure pour la session principale. Chaque attente plus longue ajoute :

**1,15 × le contexte du moment**

Un agent de 150 000 tokens qui attend 6 minutes repaie donc l'équivalent de 172 000 tokens, sans rien produire.

## 4. Le rendement du token
Sur le modèle du taux de rendement synthétique des ateliers : trois taux, multipliés, donnent un seul pourcentage.

**Rendement = M × L × Q** et **coût utile = Rendement × coût total**

| Taux | Question | Calcul |
|---|---|---|
| **M**, mémoire | A-t-on repayé du contexte après une attente ? | (coût − surcoût des attentes) ÷ coût |
| **L**, longueur | Les sessions sont-elles trop longues ou trop courtes ? | coût à la bonne longueur ÷ coût sans les attentes |
| **Q**, qualité | Le travail est-il resté bon ? | 1 − taux de rebut |

Le coût d'une tâche restée bonne devient **K = coût utile ÷ (Rendement × tâches bonnes)**. À 50 % de rendement, chaque tâche coûte deux fois son coût utile.

Chez nous : **M = 78 %**, mesuré. **L ≈ 96 à 98 %**, estimé. **Q : pas encore mesuré.** Le rendement ne dépasse donc pas 76 % environ. Exemple fictif : avec 10 % de rebut, il serait de 0,78 × 0,97 × 0,90 = **68 %**.

Limite : le rendement ne voit pas une tâche inutile mais bien faite. La question « fallait-il la lancer ? » reste humaine. Et on ne compare que des mesures faites avec les mêmes prix et le même modèle.

## Ce que ça donne sur nos sessions
Une semaine, deux machines, sessions d'au moins 10 réponses. B, a, n et S sont relevés dans chaque session : la formule **explique** le coût, elle ne l'a pas prédit d'avance.

| Sessions | Nombre | Écart total entre formule et réel |
|---|---|---|
| Principales, machine 1 / machine 2 | 196 / 170 | −0,1 % / −0,1 % |
| Agents, machine 1 / machine 2 | 422 / 447 | **−32 % / −40 %** |

L'écart des agents a montré ce qui manquait : le point 3. Sur la même semaine, `memoire-perdue.py` trouve **29 et 36 % du coût des agents** repayés après une attente, contre 1 % pour les sessions principales. En tout, **environ 22 % de la dépense**. Sur 2 114 réponses d'agents sans cache, 2 025 suivent une attente de 5 à 60 minutes.

## Faire
1. Un agent **lance un long essai et rend la main**. Un programme attend, puis réveille la session principale.
2. Attente certaine de plus de 5 minutes : finir l'agent avec une fiche courte, en relancer un neuf ensuite s'il le faut.
3. Vérifier chez soi la durée du cache : le tableau de `memoire-perdue.py` montre après quelle attente il se perd.
