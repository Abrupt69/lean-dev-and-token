# Les méthodes du lean, traduites pour une IA

Une seule méthode à la fois, choisie par le problème. Les traductions sont les nôtres ; leur effet n'est pas encore mesuré, sauf indication.

| Problème | Méthode | Où |
|---|---|---|
| Un gros poste à réduire | DMAIC | [dmaic.md](dmaic.md) |
| Une petite amélioration, vite | PDCA | ci-dessous |
| La même erreur revient | 5 pourquoi, puis détrompeur | ci-dessous |
| Le rendement baisse, cause inconnue | Muri, Mura, Muda | ci-dessous |
| Le budget fond trop vite | Takt | ci-dessous |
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
