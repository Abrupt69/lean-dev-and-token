<h1 align="center">Lean Dev and Token</h1>

<p align="center"><b>La méthode lean, appliquée au développement avec une IA.</b><br>
Toute la démarche, du premier problème au dernier chiffre.<br>
Des skills gratuits pour <a href="https://code.claude.com/docs">Claude Code</a>, en français et en anglais.<br>
Par <b>Dorian Boyer</b>, ingénieur amélioration continue.</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/banniere-fr-sombre.svg">
  <img src="images/banniere-fr-clair.svg" alt="Un trait emmêlé devient une ligne droite avec sept étapes : file, photo, avant, modifier, après, entrée, fini" width="100%">
</picture>

<p align="center"><a href="#commencer">Commencer</a> · <a href="#la-démarche">La démarche</a> · <a href="#larrivée--le-trs-dun-token">Le TRS</a> · <a href="#où-ça-peut-aller">La suite</a> · <a href="#les-quatre-skills">Les skills</a> · <a href="SYNTHESE.md">En une page</a> · <a href="README.md">English</a></p>

Développer avec une IA va très vite, au début. Puis on ouvre trop de sujets, on attend, on refait, et chaque étape coûte plus cher. Un ingénieur amélioration continue y a reconnu un problème d'atelier, et lui a appliqué les méthodes de l'atelier.

## Commencer

**Sans rien installer :** [copiez les instructions](INSTRUCTIONS.md) dans les réglages de Claude.

**Avec les outils :** téléchargez ce dépôt, ouvrez un terminal dans son dossier, puis :

```bash
mkdir -p ~/.claude/skills
cp -r fr/lean-token ~/.claude/skills/
python3 ~/.claude/skills/lean-token/scripts/verifie.py
```

La dernière ligne contrôle les outils sur votre machine, en une minute environ. Ensuite, dans Claude Code, dites simplement « les tests sont trop longs », ou tapez `/lean-token`. Il faut Python 3.8 ou plus. Essayé sous Linux seulement.

## La démarche

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/dmaic-fr-sombre.svg">
  <img src="images/dmaic-fr-clair.svg" alt="DMAIC en cinq étapes : définir, mesurer, analyser, innover, contrôler" width="100%">
</picture>

### D. Définir : ça part dans tous les sens

Au bout de quelques jours, chaque étape coûtait plus cher que la précédente, et une version ne finissait plus.

> « Viens on arrête tout, on fait un point après, ça part dans tous les sens un peu, non ? »

### M. Mesurer : où part vraiment la dépense ?

Une semaine de travail, comptée :

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/chiffres-fr-sombre.svg">
  <img src="images/chiffres-fr-clair.svg" alt="82 % du coût est du contexte chargé ou relu ; un agent coûte 4,3 fois plus au bout de cinq jours ; 28 % du coût est payé deux fois, à force d’attendre" width="100%">
</picture>

L'IA passe l'essentiel de son budget à lire, pas à écrire. Et quand un agent attend plus de cinq minutes, sa mémoire temporaire expire : il relit tout, et on repaie tout.

### A. Analyser : la cause, pas le coupable

| | En usine | Avec une IA |
|---|---|---|
| **Muda** | le gaspillage | relire, attendre, refaire |
| **Muri** | la surcharge | trop d'agents, trop de sujets ouverts |
| **Mura** | l'irrégularité | tout lancer d'un coup, puis attendre |

Cinq « pourquoi ? » plus tard, la cause n'était pas le modèle. **Rien ne nous empêchait de commencer autre chose avant d'avoir fini.** [Les cinq pourquoi](HISTOIRE.md)

Et un piège : **un token économisé n'est pas forcément un token bien utilisé.** Si l'on supprime un contrôle utile, il faut parfois refaire le travail, et l'on repaie.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/trois-fr-sombre.svg">
  <img src="images/trois-fr-clair.svg" alt="Un token bien utilisé fait avancer le travail. Un token vraiment économisé n’a jamais manqué. Une fausse économie revient se faire payer." width="100%">
</picture>

### I. Innover : une tâche commence, une tâche finit

C'est le pièce à pièce. Et comme une règle s'oublie, un programme la fait respecter, comme un détrompeur (poka-yoke) : sans tâche ouverte, l'enregistrement est refusé.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/methode-fr-sombre.svg">
  <img src="images/methode-fr-clair.svg" alt="Sept étapes : file, photo, essais avant, modification dans une copie, essais après, entrée d’un seul bloc, fini. Un raté mène à une deuxième tentative, puis au retour dans la file" width="100%">
</picture>

1. **Une seule tâche ouverte.** Ce qui change le projet passe l'un après l'autre. Ce qui le lit seulement peut avancer en parallèle.
2. **Comparer avant et après.** Les anciens ratés sont connus, donc un nouveau se voit.
3. **Deux tentatives, puis retour.** On ne répare jamais par-dessus une réparation.

Pour essayer le verrou seul, depuis un dépôt git : `python3 /chemin/vers/lean-dev-and-token/atelier/une-tache.py installe`.

On prépare aussi une seule fois ce qui ne change pas (SMED), et l'on ne charge que le nécessaire :

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/resultats-fr-sombre.svg">
  <img src="images/resultats-fr-clair.svg" alt="Durées avant et après, sur quatre tâches" width="100%">
</picture>

### C. Contrôler : plus vite, mais toujours aussi bien ?

12 essais courants, rejoués sur l'ancienne et la nouvelle version : mêmes réponses, à part les temps de calcul et les contrôles ajoutés. Puis sept fautes introduites exprès, pour voir si les essais les trouvaient : deux sont passées au travers, et les contrôles ont été corrigés. [Les preuves](PREUVES.md)

## L'arrivée : le TRS d'un token

En usine, le TRS (taux de rendement synthétique) dit quelle part du temps prévu une machine passe à produire de bonnes pièces. Adapté à l'IA : sur 100 tokens payés, combien ont vraiment servi ?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/cent-fr-sombre.svg">
  <img src="images/cent-fr-clair.svg" alt="Sur 100 tokens payés : avant, 73 au mieux ont servi ; depuis, 97 au mieux" width="100%">
</picture>

| **Rendement = M × L × Q** | La question | Avant, 7 jours | Depuis, 16 premières heures |
|---|---|---|---|
| **M**, mémoire | A-t-on repayé du contexte après une attente ? | 75 % | 99 % |
| **L**, longueur | Les sessions ont-elles la bonne longueur ? (estimé) | 97 % | 97 % |
| **Q**, qualité | Le travail est-il resté bon ? | non mesurée | non mesurée |
| **M × L** | Le rendement, sans la qualité | **73 %** | **97 %** |

**97 % est un plafond, pas encore notre TRS** : avec 10 % de travail à refaire, il tomberait à 87 %. M a surtout augmenté parce que nous lançons beaucoup moins d'agents. À travail comparable, l'économie de tokens est d'environ 3 % ; l'estimation haute est de 24 %. [Le calcul](fr/lean-token/references/formule.md)

Il se lit comme en atelier : avant d'acheter une deuxième machine, on regarde le rendement de la première. Avant d'ajouter un agent, c'est pareil.

## Où ça peut aller

C'est tout jeune, et nous ne savons pas encore comment ce skill sera utilisé ailleurs. Voici des pistes, pas des promesses :

1. **Mesurer la qualité**, en comptant les tâches qu'il a fallu refaire, pour obtenir un TRS complet.
2. **L'essayer sur d'autres projets** : un site, une application, des documents. Les mêmes fuites reviennent-elles ?
3. **Suivre le TRS d'une équipe** : plusieurs personnes, plusieurs agents, un même chiffre, une alerte quand il baisse.
4. **Faire le chemin inverse** : ramener l'IA dans l'atelier, avec [`lean-token-qualite`](fr/lean-token-qualite/SKILL.md) (Pareto, TRS, cartes de contrôle), encore à l'essai.

Vous l'essayez sur un autre projet ? [Racontez-nous](https://github.com/Abrupt69/lean-dev-and-token/issues), surtout si ça n'a rien donné. Sans données confidentielles : un petit fichier inventé suffit.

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

## Ce qu'on n'a pas prouvé
- **Le gain.** Les premiers chiffres donnés plus haut couvrent 16 heures d'une mesure partielle. C'est une tendance, pas une preuve. Les suivants seront ajoutés, bons ou mauvais.
- **Ailleurs que chez nous.** Un projet principal, une seule équipe, pas de groupe témoin.
- **La qualité sur de vraies données.** Les calculs retrouvent des exemples publiés, mais le skill n'a pas encore servi en atelier.

L'IA qui a rédigé cette page a aussi participé au travail. [Nos calculs, nos erreurs et leurs corrections](HISTOIRE.md#combien-peut-on-gagner-)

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

## Ce que fait le skill
- **Au départ** : il regarde le projet et la machine, mesure, et tire les leçons de ce qui existe déjà. Il demande avant d'installer quoi que ce soit.
- **Avant chaque tâche**, dès qu'il en a quelques-unes derrière lui : un devis, avec le temps, le coût et la qualité habituelle.
- **Pendant** : une tâche à la fois, et un arrêt avant de saturer la machine.
- **Après** : un retour d'expérience, puis une seule amélioration, mesurée.
- **À la fin** : la fiche du projet et le tableau SQDCEP (sécurité, qualité, délai, coût, environnement, personnes).

Pas encore prouvé : que les devis deviennent plus justes avec le temps. Il faut une vingtaine de tâches notées.

## Licence
[MIT](LICENSE), © 2026 Dorian Boyer.
