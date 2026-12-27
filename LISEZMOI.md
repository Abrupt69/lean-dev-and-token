<h1 align="center">Lean Dev and Token</h1>

<p align="center"><b>Un token économisé n'est pas forcément un token bien utilisé.</b><br>
La méthode lean, venue de l'usine, pour développer plus vite et dépenser moins de tokens.<br>
Des skills gratuits pour <a href="https://code.claude.com/docs">Claude Code</a>, en français et en anglais.</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/banniere-fr-sombre.svg">
  <img src="images/banniere-fr-clair.svg" alt="Un trait emmêlé devient une ligne droite avec sept étapes : file, photo, avant, modifier, après, entrée, fini" width="100%">
</picture>

<p align="center"><a href="#commencer">Commencer</a> · <a href="#les-quatre-skills">Les skills</a> · <a href="#la-méthode">La méthode</a> · <a href="SYNTHESE.md">En une page</a> · <a href="HISTOIRE.md">L'histoire</a> · <a href="README.md">English</a></p>

Une personne construit un jeu vidéo avec deux IA. Au début, ça va vite. Cinq jours plus tard, chaque pas coûte plus cher et la version ne finit plus. On a compté où partait la dépense :

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/chiffres-fr-sombre.svg">
  <img src="images/chiffres-fr-clair.svg" alt="82 % du coût est du contexte chargé ou relu ; un agent coûte 4,3 fois plus au bout de cinq jours ; 28 % du coût est payé deux fois, à force d’attendre" width="100%">
</picture>

La cause n'était pas le modèle. **Rien ne nous empêchait de commencer autre chose avant d'avoir fini.** On a donc transformé nos règles en programmes. [Lire l'histoire et les calculs](HISTOIRE.md)

## Les méthodes de l'usine, appliquées à une IA

Avant d'acheter une deuxième machine, un bon atelier regarde le rendement de la première. Nous avons fait de même avec les tokens : trouver le gaspillage, trouver sa cause, puis la bloquer.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/usine-fr-sombre.svg">
  <img src="images/usine-fr-clair.svg" alt="Avant, sur 7 jours : 25 % du coût payé deux fois. Depuis, sur les 16 premières heures : moins de 1 %" width="100%">
</picture>

**Premiers chiffres, encore approximatifs**, comptés sur un seul de nos deux ordinateurs (27 décembre 2026) :

| | Avant, 7 jours | Depuis, 16 premières heures |
|---|---|---|
| Coût payé deux fois, après une attente | 25 % | moins de 1 % |
| Temps passé à attendre | 25 % | presque 0 % |
| Tokens économisés (estimation) | | 3 à 24 % |

Ces chiffres sont à lire avec prudence. Avant, les agents représentaient les deux tiers du coût sur cet ordinateur ; depuis, nous n'en avons presque pas lancé. Cela explique l'essentiel de la baisse : 24 % est donc l'estimation haute. À travail comparable, l'économie est d'environ 3 %. Le deuxième ordinateur n'est pas encore compté, et la qualité n'entre pas dans ces chiffres.

### Le TRS d'un token

Tout le monde compte les tokens économisés. Mais un token économisé n'est pas forcément un token **bien utilisé** : si l'on supprime un contrôle utile, on risque de devoir refaire le travail. L'usine a un indicateur pour cela : le TRS (taux de rendement synthétique), la part du temps prévu pendant laquelle une machine produit de bonnes pièces. Nous l'avons adapté à l'IA : la part de la dépense qui a vraiment servi. [L'explication sans jargon, en une page](SYNTHESE.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/cent-fr-sombre.svg">
  <img src="images/cent-fr-clair.svg" alt="Sur 100 tokens payés : avant, 73 au mieux ont servi ; depuis, 97 au mieux" width="100%">
</picture>

Les trois taux se multiplient : un seul mauvais taux suffit à faire chuter le résultat.

| **Rendement = M × L × Q** | La question | Avant | Depuis |
|---|---|---|---|
| **M**, mémoire | A-t-on repayé du contexte après une attente ? | 75 % | 99 % |
| **L**, longueur | Les sessions ont-elles la bonne longueur ? (estimé) | 97 % | 97 % |
| **Q**, qualité | Le travail est-il resté bon ? | non mesurée | non mesurée |
| **M × L** | Le rendement, sans la qualité | **73 %** | **97 %** |

Tant que la qualité n'est pas mesurée, 97 % est un plafond et non notre TRS : avec 10 % de travail à refaire, il tomberait à 87 %. De plus, comme expliqué plus haut, M a surtout augmenté parce que nous n'avons presque plus lancé d'agents. [Le détail du calcul](fr/lean-token/references/formule.md)

## Commencer

**Sans rien installer :** [copiez les instructions](INSTRUCTIONS.md) dans les réglages de Claude.

**Avec les outils :** téléchargez ce dépôt, ouvrez un terminal dans son dossier, puis :

```bash
mkdir -p ~/.claude/skills
cp -r fr/lean-token ~/.claude/skills/
python3 ~/.claude/skills/lean-token/scripts/verifie.py
```

La dernière ligne contrôle les outils sur votre machine, en une minute environ. Ensuite, dans Claude Code, dites simplement « les tests sont trop longs », ou tapez `/lean-token`. Il faut Python 3.8 ou plus. Essayé sous Linux seulement.

## Les quatre skills

| Skill | Quand s'en servir | État |
|---|---|---|
| [`lean-token`](fr/lean-token/SKILL.md) | L'IA dépense trop, relit, refait, ou une version ne finit pas. Tout projet, même sans code | utilisé sur notre projet |
| [`lean-token-jeux`](fr/lean-token-jeux/SKILL.md) | Un jeu ou de la 3D, surtout sous Godot | utilisé sur un jeu |
| [`lean-token-web`](fr/lean-token-web/SKILL.md) | Un site ou une application, C#/Angular ou PHP | en essai |
| [`lean-token-qualite`](fr/lean-token-qualite/SKILL.md) | Un tableau de mesures ou de défauts : Pareto, TRS, carte de contrôle, Cp/Cpk, R&R | en essai |

`lean-token` est la base. Les autres s'ajoutent à côté, avec la même commande : `cp -r fr/lean-token-qualite ~/.claude/skills/`.

**Ce que ça donne**, avec un petit fichier de défauts fourni en exemple :

```text
$ python3 fr/lean-token-qualite/scripts/pareto_trs.py pareto \
    fr/lean-token-qualite/essais/exemples/pareto.csv --quantite nombre
Pareto sur 6 ligne(s), total 200, colonne « nombre »
* rayure                                  96   48.00 %   48.00 %
* bavure                                  54   27.00 %   75.00 %
* choc                                    30   15.00 %   90.00 %
  cote                                    12    6.00 %   96.00 %
  manque                                   6    3.00 %   99.00 %
  autre                                    2    1.00 %  100.00 %
80 % du total : 3 cause(s) sur 6 (marquées *).
```

Le programme calcule, l'IA explique, la personne décide.

## La méthode

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/methode-fr-sombre.svg">
  <img src="images/methode-fr-clair.svg" alt="Sept étapes : file, photo, essais avant, modification dans une copie, essais après, entrée d’un seul bloc, fini. Un raté mène à une deuxième tentative, puis au retour dans la file" width="100%">
</picture>

1. **Une seule tâche ouverte.** Ce qui change le projet passe l'un après l'autre. Ce qui le lit seulement peut avancer en parallèle.
2. **Comparer avant et après.** Les anciens ratés sont connus, donc un nouveau se voit.
3. **Deux tentatives, puis retour.** On ne répare jamais par-dessus une réparation.

**Les essais vont du plus rapide au plus long**, avec arrêt au premier raté : ça se lit, ce qu'on a fait marche, ce qui y est relié marche, l'essentiel marche, puis tout le reste derrière.

| Qui | Pour quoi |
|---|---|
| Le programme | Compter, comparer, ranger la file, tenir le verrou, dire oui ou non |
| L'IA | Comprendre, trouver la cause, écrire la correction et le programme |
| L'humain | La direction, le goût, la priorité, le risque, le « c'est bon » |

Pour essayer le verrou seul, depuis un dépôt git : `python3 /chemin/vers/lean-token/atelier/une-tache.py installe`.

## Ce qu'on n'a pas prouvé
- **Le gain.** Les premiers chiffres donnés plus haut couvrent 16 heures sur un seul ordinateur. C'est une tendance, pas une preuve. Les suivants seront ajoutés, bons ou mauvais.
- **Ailleurs que chez nous.** Un projet principal, une seule équipe, pas de groupe témoin.
- **La qualité sur de vraies données.** Les calculs retrouvent des exemples publiés, mais le skill n'a pas encore servi en atelier.

L'IA qui a rédigé cette page a aussi participé au travail. [Nos calculs, nos erreurs et leurs corrections](HISTOIRE.md#combien-peut-on-gagner-)

## Essayez-le, et dites-nous ce qui casse
Ce qui est faux, pas clair ou inutile nous intéresse plus qu'un compliment. [Écrivez-le ici](https://github.com/Abrupt69/lean-dev-and-token/issues), sans données confidentielles : un petit fichier inventé qui montre le problème suffit.

## Pour aller plus loin
| Page | Ce qu'on y trouve |
|---|---|
| [L'histoire et les chiffres](HISTOIRE.md) | La semaine jour par jour, les cinq pourquoi, le DMAIC, le gain possible, les travaux des autres |
| [Les instructions à copier](INSTRUCTIONS.md) | Le texte à coller dans Claude et dans Claude Code |
| [Le DMAIC du token](fr/lean-token/references/dmaic.md) | La démarche pas à pas, sur n'importe quel projet |
| [Les méthodes du lean pour une IA](fr/lean-token/references/methodes.md) | Muri, Mura, Muda, 5 pourquoi, PDCA, takt, 5S, SMED : laquelle pour quel problème |
| [Les antisèches d'expert](fr/lean-token/references/antiseches.md) | Une preuve au lieu d'un souvenir : un petit modèle passe de 2 à 9 bonnes réponses sur 10 |
| [Les erreurs déjà payées](fr/lean-token/references/deja-paye.md) | Onze erreurs qui nous ont coûté cher, et quoi faire à la place |
| [Contrôler le contrôle](fr/lean-token-qualite/references/rex.md) | Onze erreurs vécues sur des essais et des contrôles, et cinq questions avant de dire « prouvé » |
| [Les outils](OUTILS.md) | Chaque script, nos avant / après essai par essai, les limites, les sources |
| [Une nuit sur les essais](EXPERIENCE.md) | Ce qui a marché, ce qui n'a rien donné, nos erreurs |
| [Les preuves](PREUVES.md) | Ce qu'on a contrôlé et comment |
| [Qui fait quoi](fr/lean-token/references/qui-fait-quoi.md) | Confier une tâche répétée à un programme |
| [La formule du coût](fr/lean-token/references/formule.md) | Une session, une attente, le rendement du token en un pourcentage. Notre plus grosse fuite mesurée : 28 % |
| [Les sept cas](fr/lean-token/references/cas.md) | Essais ou démarrage trop longs : signes, gestes, pièges |
| [Lire moins](fr/lean-token/references/lire-moins.md) | Les vieilles sorties relues, et ce que nous apprennent Lean AI, Caveman et Token Optimizer |
| [Gros projets](fr/lean-token/references/gros-projets.md) | Petites versions fermées, essais en cascade |

## Licence
[MIT](LICENSE).
