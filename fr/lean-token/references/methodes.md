# Les méthodes du lean, traduites pour une IA

Une seule méthode à la fois, choisie par le problème. Les traductions sont les nôtres ; leur effet n'est pas encore mesuré, sauf indication.

| Problème | Méthode | Où |
|---|---|---|
| Un gros poste à réduire | DMAIC | [dmaic.md](dmaic.md) |
| Une petite amélioration, vite | PDCA | ci-dessous |
| La même erreur revient | 5 pourquoi, puis détrompeur | ci-dessous |
| Le rendement baisse, cause inconnue | Muri, Mura, Muda | ci-dessous |
| Le budget fond trop vite | Takt | ci-dessous |
| On ne sait pas quand ce sera fini, ni combien ça coûtera | Devis | ci-dessous |
| Règles, fichiers et outils s'entassent | 5S | ci-dessous |
| Le démarrage pèse lourd | SMED | ci-dessous |
| Combien de ce qu'on paie sert ? | TRS du token | [formule.md](formule.md) |
| Un fait précis à affirmer | Antisèche et preuve | [antiseches.md](antiseches.md) |
| Trop de choses ouvertes | Une tâche ouverte à la fois | [le skill](../SKILL.md), cas 8 |

## Muri, Mura, Muda : où chercher la cause
Le rendement montre surtout le Muda. Muri et Mura le produisent souvent : les chercher d'abord.

| Perte | Avec une IA | Première réponse |
|---|---|---|
| **Muri**, surcharge | trop de contexte, de missions ou d'agents à la fois | limiter ce qui est ouvert |
| **Mura**, irrégularité | rafales puis attentes, missions de tailles très inégales | découper en tâches de taille proche |
| **Muda**, gaspillage | contexte repayé, reprises, doublons | supprimer la cause, pas l'effet |

## 5 pourquoi : dès qu'une erreur revient
- **Quand** : une erreur faite deux fois, ou une seule qui a coûté cher. Pas pour chaque détail.
- **Chaque réponse s'appuie sur une preuve** : journal, essai ou mesure. Une IA sait inventer cinq réponses qui sonnent bien. Sans preuve, écrire « supposé » et vérifier.
- **S'arrêter** à une cause sur laquelle on peut agir, que ce soit au troisième ou au sixième. Jamais à une personne, ni à « l'IA s'est trompée ».
- **Relire à l'envers** avec « donc » : la chaîne doit tenir dans les deux sens.

Exemple mesuré : 28 % du coût est repayé. Pourquoi ? Le cache a expiré. Pourquoi ? L'agent est resté plus de 5 minutes sans répondre. Pourquoi ? Il attendait un essai. Pourquoi lui ? Rien d'autre ne surveillait l'essai. Cause : aucune règle ne l'interdisait.

## Détrompeur (poka-yoke) : la fin des 5 pourquoi
Première fois : une leçon écrite. Deuxième fois : un programme qui empêche l'erreur, ou la montre tout de suite. Une consigne s'oublie, un blocage non. Vérifier qu'il bloque, en refaisant l'erreur exprès.

## PDCA : la petite boucle
Préparer (le changement et le résultat attendu, écrits avant), faire une fois, vérifier, garder ou retirer. C'est la boucle de chaque version ([rex.md](rex.md)). Cause inconnue ou poste important : passer au DMAIC.

## Takt : le budget par tâche
À l'usine, takt = temps disponible ÷ pièces demandées. Ici :

**Takt = budget de tokens restant ÷ tâches bonnes encore à livrer**

Le comparer au coût réel d'une tâche restée bonne (`cout-par-tache.py`, même unité).
- **Coût plus bas que le takt** : ça passe.
- **Coût plus haut** : le budget ne suffira pas. Retirer des tâches ou monter le rendement, avant de commencer. Jamais alléger les contrôles.

Exemple fictif : 60 millions restants, 20 tâches, takt de 3 millions. À 4 millions la tâche, 15 seulement passeront.

Ce n'est ni une vitesse ni une puissance : les watts dépendent des tokens par seconde et de l'énergie de chacun.

## Devis : avant de lancer
Le takt dit ce qu'on peut dépenser. Le devis dit ce que la tâche va sans doute prendre, et la personne décide **avant**.

**Coefficient = réel ÷ première idée** et **devis = première idée × coefficient du milieu** (la médiane des tâches semblables)

1. **Avant** : l'IA regarde les fichiers concernés, puis écrit sa première idée, en minutes et en tokens. Elle ne la retouche plus jamais. Sur un dépôt Git, l'outil du [dépôt](https://github.com/Abrupt69/lean-dev-and-token/tree/main/atelier) `une-tache.py commence "nom" --qui MOI --idee 40` tient le carnet tout seul : heures, idée, essais ratés.
2. `devis.py CARNET --duree 40` la corrige, et donne une fourchette, la qualité habituelle et la confiance.
3. **Après** : noter le réel et le nombre de refus au contrôle. Sans l'outil, une ligne par tâche suffit : `{"nom": "porte", "debut": "2026-12-27 05:07", "fin": "2026-12-27 06:40", "idee": 60, "refus": 0}`. Les tokens se lisent avec `--transcriptions DOSSIER`.
4. `devis.py CARNET --bilan` compare l'annoncé au réel : livré en avance, à l'heure ou en retard, de combien, et coût prévu contre coût réel. Il dit aussi si l'idée corrigée se trompe moins que la première idée. Pour le coût, noter `--idee-tokens` en commençant.

| Le devis | D'où il vient |
|---|---|
| **Temps** | réel ÷ idée des tâches finies |
| **Coût** | pareil en tokens, comparé au takt |
| **Qualité** | part des tâches bonnes du premier coup |

Exemple réel, une seule tâche : annoncée 1 h, faite en 1 h 32, coefficient 1,53. Une tâche semblable pensée à 40 minutes serait donc annoncée à environ 1 h.

**En argent** : coût = millions de tokens pondérés × prix d'un million de tokens lus par le modèle.
Relire, mettre en cache et écrire ont déjà leur poids, donc un seul prix suffit (`--prix`). Exemple : 3 millions avec Claude Opus 5.6, à 4 $ le million lu, font 12 $. Prix relevé le 27/12/2026 sur la [grille officielle](https://platform.claude.com/docs/en/about-claude/pricing) : le revérifier avant de l'annoncer. Avec un abonnement, c'est un équivalent, pas la facture.

**C'est le triangle qualité, coût, délai.** On ne tire pas sur un côté sans bouger les autres : plus vite en contrôlant moins, c'est de la qualité qu'on dépense. Le lean cherche à améliorer les trois en enlevant le gaspillage. Donc toujours les annoncer ensemble.

**Pour un projet entier** : additionner les idées du **chemin critique**, la plus longue suite de tâches qui s'attendent, et donner ce total à `--duree`. Compter à part les demandes ajoutées en route : ce sont souvent elles qui repoussent la fin. Refaire le calcul à chaque tâche finie, et montrer où on en est : fini, en cours, reste.
- **En parallèle**, seulement si les tâches n'ont pas de lien, pas la même machine et pas le même budget. Dans le doute, l'une après l'autre.
- **Juste-à-temps** : le bon token, au bon moment, au rythme du takt. Ni préparer trop tôt ce qui changera, ni lancer ce que personne n'attend.
- **Heure repoussée une fois** : un imprévu. **Deux fois** : on arrête d'annoncer et on cherche la cause.
- **Piège** : gonfler la première idée pour avoir l'air juste. Le coefficient baisse et le devis redevient faux.
- **Pourquoi un carnet** : une IA seule estime mal. Dans une étude (arXiv 2604.00010, 68 tâches), les durées annoncées dépassaient le réel de 4 à 7 fois. Dans une autre (arXiv 2604.22750), celles qui explorent le projet avant de prédire leurs tokens sont les plus justes.
- **Déjà fait par d'autres** : [agent-estimate](https://pypi.org/project/agent-estimate/) (temps et coût) et [tokencast](https://pypi.org/project/tokencast/) (coût) apprennent aussi du réel. Ici, le devis ajoute la qualité et se relie au TRS, au takt et au SQDCEP. Nous ne les avons pas comparés.
- **Pas encore prouvé chez nous** : que l'écart diminue avec le temps. Il faut une vingtaine de tâches notées.

## La fiche du projet : à la fin
`devis.py CARNET --projet --prix 4 --kwh 0.2` additionne tout : temps, tokens, argent, énergie, qualité.
- **Énergie** = watts moyens **mesurés** × heures. La puissance écrite sur l'alimentation (600 W, par exemple) est un maximum, pas la dépense.
- **IA en ligne** : son énergie n'est pas donnée par tâche. Laisser vide plutôt que l'inventer.
- **Donnée absente** : la fiche dit sur combien de tâches porte chaque total. Jamais comptée comme zéro.

**Puis la boucle se referme** : la plus grosse perte de la fiche (temps, tokens, refus) devient la prochaine amélioration de la méthode ou de ce skill. Une seule à la fois, avec sa cause prouvée, mesurée avant et après sur le projet suivant. La personne donne son accord. Pas de gain : on la retire.

## SQDCEP : le tableau de bord
Six familles d'indicateurs, comme à l'atelier. Un seul chiffre par ligne, lu une fois par version. Pas mesuré : l'écrire, ne rien inventer.

| | La question | L'indicateur |
|---|---|---|
| **S**écurité | L'IA a-t-elle fait une chose risquée sans accord ? | paiements, publications, suppressions sans oui : zéro |
| **Q**ualité | Bon du premier coup ? | tâches sans refus ni reprise (`devis.py`) |
| **D**élai | Fini à l'heure annoncée ? | tâches livrées à temps, et de combien (`devis.py --bilan`) |
| **C**oût | Combien de tokens ont servi ? | rendement, et coût par tâche restée bonne comparé au takt |
| **E**nvironnement | Combien d'énergie ? | wattheures par réponse, seulement si on peut les mesurer |
| **P**ersonnes | L'équipe est-elle à la bonne taille, et la personne sereine ? | nombre d'agents en même temps ; une question à la personne, à chaque version |

L'énergie et les tokens restent deux lignes séparées : l'une ne prouve pas l'autre.

## Les plus demandés à portée de main (high runners)
En atelier, les pièces les plus demandées sont rangées près du poste. Ici aussi : compter ce qui est relu ou relancé le plus souvent, et le mettre au plus court (fiche d'une page, script, réponse gardée). Le reste va plus loin, mais n'est pas jeté. Vérifier que l'ensemble y gagne : chez nous, un réglage qui écrivait deux fois plus vite lisait six fois plus lentement.

## 5S : entre deux versions
1. **Supprimer** : règles, outils et fichiers qui ne servent plus. Proposer la liste, la personne décide.
2. **Ranger** : une information, un seul endroit.
3. **Nettoyer** : copies, essais et dossiers laissés derrière soi, seulement les siens.
4. **Standardiser** : même nom, même place, même fiche de reprise.
5. **Suivre** : une nouvelle règle n'entre que si une ancienne sort, ou si elle prouve son gain.

Une règle qui protège (essai, sauvegarde, sécurité) ne sort pas parce qu'elle n'a rien arrêté récemment.

## SMED : démarrer léger
Sortir du démarrage ce qui peut être prêt avant : fiche d'une page, lignes utiles déjà trouvées, essai déjà écrit. Ne charger que les outils de la tâche. Mesurer le bagage de départ avant et après.

## Vraie ou fausse économie
**Économie réelle = tokens économisés − tokens repayés ensuite.** Elle ne se juge qu'une fois la tâche finie et restée bonne.

## Laissées de côté, exprès
- **A3** : le DMAIC et la fiche d'une page font déjà le travail.
- **AMDEC** : trop lourde pour l'usage courant. À sortir si une panne peut blesser, perdre des données ou coûter cher.
- **Tout appliquer à la fois** : ce serait du Muri.
