# Lean Dev and Token

**La méthode lean, pour développer plus vite et dépenser moins de tokens.**\
Du brouillard à la méthode : la chasse aux tokens qui ne résolvent rien.

*[English](README.md)*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/fil-fr-sombre.svg">
  <img src="images/fil-fr-clair.svg" alt="Un trait emmêlé devient une ligne droite avec sept étapes : file, photo, avant, modifier, après, entrée, fini" width="100%">
</picture>

Pendant une semaine, une personne a construit un jeu vidéo avec deux IA. Ça allait vite. Puis chaque pas a coûté plus cher que le précédent, et une version n'a plus voulu finir.

Cette page raconte ce qu'on a vu, ce qu'on a mesuré, et la méthode qui en est sortie. Elle est rangée dans un skill pour [Claude Code](https://code.claude.com/docs), avec ses outils. **On ne sait pas encore combien elle fait gagner :** les chiffres d'après seront ajoutés ici, bons ou mauvais.

[L'histoire](#lhistoire) · [Les chiffres](#ce-que-les-chiffres-ont-dit) · [La méthode](#la-méthode) · [Installer le skill](#installer-le-skill)

## En trente secondes
- **Environ 82 % de notre coût, c'était du contexte chargé ou relu.** L'écriture n'en faisait que 18 %.
- **Un agent coûtait 4,3 fois plus cher au bout de cinq jours**, alors qu'on en lançait deux fois moins.
- **Notre plus grosse fuite mesurée : environ 28 % du coût payé deux fois**, presque toujours parce qu'un agent avait attendu plus de cinq minutes.
- D'où un indicateur, [le rendement du token](fr/lean-token/references/formule.md) : mémoire × longueur × qualité, comme le TRS d'une machine. Chez nous, 70 % au mieux.
- Accélérer les essais a marché, et le total a continué de monter.
- La cause retenue n'était pas le modèle. **Rien ne nous empêchait de commencer autre chose avant d'avoir fini.**
- On a donc transformé nos règles en programmes : une file, un verrou, des essais avant et après, un retour en arrière.

## L'histoire

**1. Le brouillard, jours 1 et 2.** Pas de plan. On essaie, on regarde, on jette. Ça coûte peu, et c'est la bonne façon de trouver une direction. L'erreur serait d'y rester.

**2. Tout en même temps, jours 3 et 4.** Plusieurs agents travaillent en parallèle, le projet gonfle, le neuf s'empile sur l'ancien. L'humain le sent le premier :

> « Viens on arrête tout, on fait un point après, ça part dans tous les sens un peu, non ? »

On a fait le point. On n'a pas posé de limite. Le lendemain, devant un calcul de neuf heures, il demande : « On pouvait pas mettre une règle à la place ? » Toute la méthode tient dans cette phrase, mais on ne l'avait pas encore vue.

**3. On accélère le mauvais endroit, jour 5.** Les essais sont lents, alors on les accélère, jusqu'à 15 fois. [Les gains sont réels](OUTILS.md). Pourtant, la dépense du jour continue de monter. On avait amélioré une machine de l'atelier, pas l'atelier.

**4. Le même défaut, deux fois, jours 6 et 7.** Dans le jeu, des personnages tournent sur eux-mêmes. La correction existe. Mais une deuxième copie du projet ne l'a jamais reçue, et le défaut revient à l'écran. Une correction n'existe que si elle est partout où le défaut peut apparaître.

**5. On mesure enfin, nuit du jour 7.** On découpe la dépense pour la première fois. Le plus gros n'est pas du travail, c'est de la relecture. Et la version en cours n'a aucune raison de finir : chaque idée y entre, et chaque ajout relance ses essais.

**6. Le déclic.** L'humain résume :

> « Une tâche commence, une tâche finit. On voit qu'elle fonctionne, on passe à l'autre. »

> « If, non, on revient en arrière, et ainsi de suite. »

La deuxième phrase est déjà un programme. On l'a donc écrit.

## Ce que les chiffres ont dit

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/agents-fr-sombre.svg">
  <img src="images/agents-fr-clair.svg" alt="Du 22 au 26 décembre, les agents lancés par jour passent de 166 à 82, et le coût moyen d’un agent monte de 0,9 à 4,1 millions d’unités pondérées" width="100%">
</picture>

| Une semaine, deux machines | Portable | Fixe |
|---|---|---|
| Contexte, chargé ou relu | 81 % | 85 % |
| Écriture | 19 % | 15 % |
| Part du coût due aux agents | 66 % | 80 % |
| Agents lancés | 311 | 370 |

Une « unité pondérée » vaut un token lu sans cache. Les autres suivent la [grille publique d'Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) : mis en cache, 1,25 pour 5 minutes ou 2 pour une heure ; relu du cache, 0,05 sur nos modèles ; écrit par le modèle, 5. Ce n'est pas une facture, et rien ne dit qu'un abonnement compte pareil.

*Corrigé le 27 décembre : les premiers chiffres supposaient 1,25 et 0,1 partout. Relire coûte donc moins qu'annoncé, et recharger après une attente coûte plus.*

On ne sait pas pourquoi chaque agent est devenu plus cher. Un projet plus gros, des missions plus longues, plus d'essais à lire : on ne peut pas les départager.

## Les cinq pourquoi

| Pourquoi ? | Parce que |
|---|---|
| Pourquoi la version ne finissait-elle pas ? | Ses essais recommençaient sans cesse. |
| Pourquoi recommençaient-ils ? | Le contenu changeait pendant qu'ils tournaient. |
| Pourquoi changeait-il ? | Chaque demande entrait dans la version ouverte. |
| Pourquoi y entrait-elle ? | Rien ne séparait cette version de la suivante. |
| Pourquoi rien ne les séparait ? | La règle était dite. Aucun programme ne la faisait respecter. |

L'IA a sa part : elle a accepté chaque ajout, sans jamais répondre « ça, c'est pour la version d'après ».

## La méthode

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/methode-fr-sombre.svg">
  <img src="images/methode-fr-clair.svg" alt="Sept étapes : file, photo, essais avant, modification dans une copie, essais après, entrée d’un seul bloc, fini. Un raté mène à une deuxième tentative, puis au retour dans la file" width="100%">
</picture>

Trois règles la font tenir.
1. **Une seule tâche ouverte.** Ce qui change le projet passe l'un après l'autre. Ce qui le lit seulement peut avancer en parallèle.
2. **Comparer avant et après.** Les anciens ratés sont connus, donc un nouveau se voit.
3. **Deux tentatives, puis retour.** On ne répare jamais par-dessus une réparation.

### Les essais en cascade
Du plus rapide au plus long, avec arrêt au premier raté : ça se lit, ce qu'on a fait marche, ce qui y est relié marche, l'essentiel marche, puis tout le reste derrière.

### Qui fait quoi

| Qui | Pour quoi |
|---|---|
| Le programme | Compter, comparer, ranger la file, tenir le verrou, dire oui ou non |
| L'IA | Comprendre, trouver la cause, écrire la correction et le programme |
| L'humain | La direction, le goût, la priorité, le risque, le « c'est bon » |

**Si ça s'écrit avec des « si » et des « sinon », c'est pour le programme.**

## L'idée derrière : un lean du token
Le lean, né dans les usines, fait la chasse au gaspillage. Ses mots collent étonnamment bien à un projet mené avec des IA.

| À l'usine | Ici |
|---|---|
| Le stock | Des versions ouvertes, du travail prêt mais pas livré |
| Le réapprentissage | Chaque agent relit le projet |
| La reprise | Le même défaut corrigé deux fois |
| L'attente | Un agent devant un essai |
| L'andon, le cordon d'alarme | Une alarme sur la dépense |
| Le poka-yoke, la pièce anti-erreur | Un verrou qui refuse une deuxième tâche |

Un token n'est pas un gaspillage en soi. **Le gaspillage, c'est le token qui ne change ni la décision, ni la qualité, ni ce qu'on garde pour la suite.** Un contrôle qui évite une reprise vaut son prix.

Il ne s'agit pas d'écrire des demandes plus courtes ni de comprimer des textes. On peut chercher à trois endroits :
- **le moteur :** combien coûte un token ?
- **l'agent :** ce token est-il utile ?
- **l'atelier :** cette tâche devait-elle seulement commencer ?

Un agent très économe gaspille tout s'il refait un travail déjà fait ailleurs. C'est pour ça qu'on commence par l'atelier, et qu'on compte ainsi :

> **coût réel = (premier essai + reprises + contrôles) ÷ tâches restées bonnes**

## Sur votre projet : le DMAIC du token
La démarche ne dépend ni du jeu, ni du langage. C'est le DMAIC du lean six sigma, appliqué aux tokens.

| Étape | Chez nous | Où on en est |
|---|---|---|
| **Définir** | Chaque pas coûte plus cher, la version ne finit pas | fait |
| **Mesurer** | Relu ou écrit, agents, par jour | fait |
| **Analyser** | Cinq pourquoi : une règle que rien ne faisait respecter | fait |
| **Améliorer** | Une tâche à la fois, un verrou, une cascade d'essais | en cours |
| **Contrôler** | Mêmes compteurs, version après version | à venir |

On a passé les mêmes compteurs sur cinq projets de la même personne. **Partout, 81 à 96 % du coût part à charger et relire du contexte**, avec les anciens rapports de prix ; ce calcul-là n'a pas été refait. Le travail écrasé, lui, reste minoritaire : 3 à 22 % des lignes de code, sur les quatre projets où on a pu le compter. Lire est souvent nécessaire : on ne sait pas encore quelle part est inutile.

[Le guide complet](fr/lean-token/references/dmaic.md) donne les commandes, les pistes et les quatre questions à se poser avant de lancer une IA.

## Combien peut-on gagner ?
*Corrigé deux fois le 27 décembre : on a annoncé 8 à 15 %, puis 2 à 15 %. Le redémarrage était supposé trop léger, et la relecture deux fois trop chère.*

On a rejoué par le calcul la semaine de travail, avec [`atelier/gain-possible.py`](atelier/gain-possible.py). **C'est une estimation, pas un gain obtenu.**

| Levier | Part du coût | Ce que ça veut dire |
|---|---|---|
| Des sessions plus courtes, 200 000 tokens au plus | **0 à 5 %** | rien si la session repart avec 125 000 tokens, ce qu'on observe après un résumé ; 5 % si elle repart avec 60 000 |
| Ne plus laisser un agent attendre plus de 5 minutes | **jusqu'à 28 %** | plafond calculé : tout ce qui a été repayé après une attente ; un agent arrêté puis relancé coûte aussi |
| Le bagage de départ de l'IA | environ 6 % | règles, outils et connecteurs, environ 55 000 tokens portés à chaque réponse ; une partie seulement peut partir |
| Un même fichier texte rouvert sans avoir changé | presque rien | on croyait le contraire ; les lectures par commande ne sont pas vues |
| Ne pas lancer un agent inutile | **pas calculable** | les agents font environ 73 % du coût, mais rien ne dit après coup lesquels étaient inutiles |

Une [étude de novembre 2026](https://arxiv.org/abs/2611.20873) estime environ 60 % d'énergie en moins en repartant d'une session neuve à chaque tâche, sur les sessions d'un seul ingénieur. Notre calcul est bien plus bas : **le gain dépend surtout de la légèreté du redémarrage.**

Ces lignes se recouvrent en partie : on ne les additionne pas. Raccourcir une session a aussi un risque, celui d'oublier une décision. Notre objectif, moitié moins, ne sera donc pas atteint en rangeant mieux : il faudra surtout **lancer moins de travail inutile**.

## Ce qu'on n'a pas prouvé
- **Le gain.** À la date de cette page, le 27 décembre 2026, la méthode a quelques heures.
- **Notre pari :** à qualité égale, limiter les tâches ouvertes économise plus que raccourcir les réponses de l'IA. Si les chiffres disent le contraire, on l'écrira.
- La méthode n'a été essayée que sur un projet. Pas de groupe témoin. L'IA qui a rédigé cette page a aussi participé au travail.

| À remplir | Avant | But | Après |
|---|---|---|---|
| Agents en sept jours | 678 * | moins de 340 | |
| Coût en sept jours, millions d'unités | 2 040 * | moins de 1 020 | |
| Coût réel par tâche restée bonne | pas mesuré | en baisse | |
| Taux de rebut (coût des reprises et des abandons) | pas mesuré | 10 %, puis 5 %, puis 2 % | |
| Régressions bloquantes après livraison | pas comptées | 0 | |

\* Sur un peu plus de six jours.

## On n'est pas les premiers
- [Lean AI](https://github.com/Coinupbtc/lean-ai), par un ingénieur qualité, mesure les gaspillages du lean dans les tokens d'un agent.
- [How Do AI Agents Waste Your Money?](https://arxiv.org/abs/2611.07238) retire 41 à 46 % du raisonnement en gardant en grande partie les résultats.
- [How Do AI Agents Spend Your Money?](https://arxiv.org/abs/2604.22750) montre que dépenser plus ne garantit pas mieux.
- [Token Reduction Is Not Cost Reduction](https://arxiv.org/abs/2607.12161) coupe 38,4 % des tokens venant des outils et voit la facture monter de 6,8 %.

On a lu les résumés des trois études, pas les textes entiers. Ce qu'on ajoute, c'est un cas daté : des causes dans l'organisation, un coût mesuré, et des programmes qui font respecter les règles.

## Installer le skill

Le skill s'appelle `lean-token`, avec `lean-token-jeux` pour les jeux, `lean-token-web` pour le web (en essai) et `lean-token-qualite` pour la qualité (en essai).
Le plus simple d'abord : [copier les instructions](INSTRUCTIONS.md) dans Claude, sans rien installer. Pour les outils et la méthode complète :

Téléchargez ce dépôt, ouvrez un terminal dans son dossier, puis :
```bash
mkdir -p ~/.claude/skills
cp -r fr/lean-token ~/.claude/skills/
python3 ~/.claude/skills/lean-token/scripts/verifie.py
```
La troisième ligne contrôle les outils sur votre machine, en une minute environ. Ensuite, dans Claude Code : `/lean-token`, ou simplement « les tests sont trop longs ». La version anglaise est dans `en/lean-token` : prenez l'une ou l'autre.

Pour essayer le verrou seul, depuis un dépôt git :
```bash
python3 /chemin/vers/lean-token/atelier/une-tache.py installe
```

**Valable pour tout projet mené avec une IA**, même sans code. Pour un jeu, un supplément à part : `cp -r fr/lean-token-jeux ~/.claude/skills/`. Python 3.8 ou plus. Essayé sous Linux seulement.

## Pour aller plus loin
| Page | Ce qu'on y trouve |
|---|---|
| [Les instructions à copier](INSTRUCTIONS.md) | Le texte à coller dans Claude et dans Claude Code |
| [Le DMAIC du token](fr/lean-token/references/dmaic.md) | La démarche pas à pas, sur n'importe quel projet |
| [Les méthodes du lean pour une IA](fr/lean-token/references/methodes.md) | Muri, Mura, Muda, 5 pourquoi, PDCA, takt, 5S, SMED : laquelle pour quel problème |
| [Les antisèches d'expert](fr/lean-token/references/antiseches.md) | Une preuve au lieu d'un souvenir : un petit modèle passe de 2 à 9 bonnes réponses sur 10 |
| [Les erreurs déjà payées](fr/lean-token/references/deja-paye.md) | Onze erreurs qui nous ont coûté cher, et quoi faire à la place |
| [Contrôler le contrôle](fr/lean-token-qualite/references/rex.md) | Onze erreurs vécues sur des essais et des contrôles, et cinq questions avant de dire « prouvé » |
| [Les outils](OUTILS.md) | Chaque script, nos avant / après essai par essai, les limites, les sources |
| [Une nuit sur les essais](EXPERIENCE.md) | Ce qui a marché, ce qui n'a rien donné, nos erreurs |
| [Les preuves](PREUVES.md) | Ce qu'on a contrôlé et comment |
| [Qui fait quoi](fr/lean-token/references/qui-fait-quoi.md) | Confier une tâche répétée à un programme |
| [La formule du coût](fr/lean-token/references/formule.md) | Une session, une attente, le rendement du token en un pourcentage. Notre plus grosse fuite mesurée : 28 % |
| [Les sept cas](fr/lean-token/references/cas.md) | Essais ou démarrage trop longs : signes, gestes, pièges |
| [Lire moins](fr/lean-token/references/lire-moins.md) | Les vieilles sorties relues, et ce que nous apprennent Lean AI, Caveman et Token Optimizer |
| [Gros projets](fr/lean-token/references/gros-projets.md) | Petites versions fermées, essais en cascade |

## Licence
[MIT](LICENSE).
