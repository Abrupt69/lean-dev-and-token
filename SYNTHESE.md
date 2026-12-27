# Un token économisé n'est pas forcément un token bien utilisé

*[English](SUMMARY.md)* · [Retour à l'accueil](LISEZMOI.md)

Par Dorian Boyer, ingénieur amélioration continue.

Avec une IA, tout le monde cherche à **économiser** des tokens. Mais dépenser moins ne veut pas dire dépenser mieux. Si l'on supprime une relecture ou un contrôle, le compteur baisse, puis il faut parfois refaire le travail. On peut même finir par payer davantage : dans une [étude](https://arxiv.org/abs/2607.12161), réduire de 38 % les tokens des sorties d'outils a fait monter la facture de 6,8 %.

La bonne question n'est donc pas « combien de tokens en moins ? », mais « **combien ont vraiment servi ?** »

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/cent-fr-sombre.svg">
  <img src="images/cent-fr-clair.svg" alt="Sur 100 tokens payés : avant, 73 au mieux ont servi ; depuis, 97 au mieux" width="100%">
</picture>

## Trois sortes de tokens
Un token est un petit morceau de texte que l'IA lit ou écrit. C'est ce qu'on paie. Chaque token entre dans l'une de ces trois cases :

| | Ce qui s'est passé | Au bureau |
|---|---|---|
| **Bien utilisé** | On l'a payé, et il a fait avancer le travail ou a évité une erreur | relire un contrat avant de le signer |
| **Vraiment économisé** | On ne l'a pas payé, et il n'a jamais manqué | annuler une réunion inutile |
| **Gaspillé** | On l'a payé, et il n'a servi à rien | relire tout le dossier après chaque pause |

**Le piège, c'est la fausse économie.** On supprime un contrôle, le compteur baisse, tout le monde est content. Puis l'erreur revient, il faut refaire le travail, et l'on paie plus cher qu'au départ. Ce qu'on avait économisé d'un côté, on le repaie de l'autre : ces tokens-là vont dans la case « gaspillé ».

## D'où vient le gaspillage
L'industrie japonaise distingue trois problèmes. Les deux premiers sont des causes, le troisième est ce que l'on voit.

| | Ce que c'est | Avec une IA |
|---|---|---|
| **Muri**, la surcharge | en demander trop à la fois | trop d'agents, trop de sujets ouverts, des conversations trop lourdes |
| **Mura**, l'irrégularité | travailler par à-coups | tout lancer en même temps, puis attendre |
| **Muda**, le gaspillage | ce qui ne sert à rien | relire, refaire, faire le même travail deux fois |

S'attaquer au Muda sans toucher au Muri ni au Mura, c'est éponger sans fermer le robinet.

## Le chiffre qui le montre : le TRS
Dans une usine, le **TRS** (taux de rendement synthétique) mesure la part du temps prévu pendant laquelle une machine produit vraiment de bonnes pièces. Nous avons repris l'idée pour l'IA : sur tout ce que l'on a payé, quelle part a vraiment servi ? On multiplie trois taux, un par question :
- **Mémoire :** a-t-elle dû tout relire après une attente ?
- **Longueur :** la conversation a-t-elle la bonne taille ?
- **Qualité :** le travail est-il resté bon ? C'est ce taux qui révèle les fausses économies.

## La démarche : DMAIC
DMAIC est une méthode d'amélioration en cinq étapes. Chacune répond à une question, et l'on ne passe pas à la solution avant d'avoir mesuré. Voici ce qu'elle a donné chez nous, en une semaine, sur un jeu vidéo développé avec deux IA :

| Étape | La question | Chez nous |
|---|---|---|
| **D**éfinir | Quel est le problème ? | Chaque étape coûte plus cher que la précédente, et une version n'en finit pas |
| **M**esurer | Où part la dépense ? | 82 % du coût sert à charger ou à relire du contexte ; 28 % du coût est payé deux fois |
| **A**nalyser | Pourquoi ? | Rien ne nous empêchait de commencer autre chose avant d'avoir fini |
| **I**nnover (améliorer) | Que faut-il changer ? | Une tâche à la fois, un programme qui attend à la place de l'IA, des essais lancés du plus rapide au plus long |
| **C**ontrôler | Le progrès tient-il ? | En cours : nous refaisons les mêmes mesures à chaque version |

Avant cela, nous avions rendu certains essais jusqu'à 15 fois plus rapides. La dépense a pourtant continué de monter : nous avions amélioré une étape sans chercher la cause du problème.

[DMAIC pour les tokens, pas à pas](fr/lean-token/references/dmaic.md)

## Et la question du début : quand, et combien ?
Le TRS dit si les tokens servent. Il restait à savoir **quand ce sera fini, et combien cela va coûter**.
- **Le takt** : le budget qui reste, divisé par les tâches à finir. C'est ce qu'on peut dépenser par tâche.
- **Le devis** : on compare le temps réel au temps annoncé des tâches passées, et l'on corrige la prochaine annonce. Il donne le temps, le coût et la qualité habituelle. Sans tâche passée, il ne dit rien.
- **La boucle** : après chaque version, on cherche d'où vient l'écart, on améliore une seule chose et on refait le devis.
- **Le SQDCEP** : à la fin, six lignes pour suivre le projet. Sécurité, qualité, délai, coût, environnement, personnes.

D'autres outils estiment déjà un temps ou un coût. Ici, le devis est relié à toute la démarche. **Il n'est pas encore prouvé** : il faut une vingtaine de tâches notées. [Le détail](fr/lean-token/references/methodes.md)

## L'outil qu'on en a tiré
Nous avons réuni cette méthode dans un **skill**, c'est-à-dire un mode d'emploi que l'IA consulte d'elle-même quand elle en a besoin. Il s'appelle **Lean Dev and Token**. Il est gratuit et s'ajoute à Claude Code.

On s'adresse à l'IA normalement. Il suffit de dire « c'est trop long » ou « ça dépense trop », et elle suit trois règles :
1. **Mesurer** où partent le temps et les tokens, avec de petits programmes, sans se fier à une impression.
2. **S'attaquer à une seule cause**, la plus importante, puis comparer avant et après.
3. **Garder ce qui marche, annuler le reste**, et ne jamais supprimer un contrôle pour aller plus vite.

Le skill de base convient à tout projet, même sans code. Trois compléments existent : un pour les jeux vidéo, un pour les sites et les applications, un pour la qualité. Les deux derniers sont encore à l'essai. Vous préférez ne rien installer ? [Copiez simplement les instructions](INSTRUCTIONS.md).

## Où on en est
Avant, le rendement était de 73 % au mieux. Sur les 16 premières heures de la méthode, il est de 97 % au mieux. Nous disons « au mieux » parce que la qualité n'est pas encore mesurée, et qu'elle ne peut que faire baisser ces chiffres.

**Ce n'est pas encore une preuve.** La mesure est partielle et porte sur moins d'une journée. De plus, nous avons lancé beaucoup moins d'agents pendant cette période, ce qui explique l'essentiel de la hausse. À travail comparable, l'économie est estimée à environ 3 %. Les prochains chiffres seront ajoutés, bons ou mauvais.

**À retenir :** avant de se demander « comment dépenser moins ? », il faut se demander « qu'est-ce qui a vraiment servi, et que faudra-t-il repayer plus tard ? »

[L'histoire complète et les calculs](HISTOIRE.md) · [Le détail du TRS](fr/lean-token/references/formule.md)
