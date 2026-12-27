# Gros projet : livrer petit, essayer en cascade

À lire quand une version n'en finit pas, quand la série d'essais dépasse 30 minutes, ou quand plusieurs chantiers avancent en même temps.

## Les signes
- La version est « presque finie » depuis des jours, et sa liste s'allonge.
- La série complète repart à chaque ajout.
- Des agents attendent des essais, les relancent ou les relisent.
- Un raté peut venir de dix changements : on cherche au lieu de corriger.

## La méthode
1. **Fermer la version.** Dès que ses essais commencent, rien n'y entre. Le neuf va dans la suivante.
2. **Découper.** Un sujet par version, redécoupé s'il le faut. Deux morceaux qui ne marchent qu'ensemble restent ensemble. Ne pas couper quand les essais rejoués coûtent plus que l'attente évitée : dix mini-versions de 15 minutes d'essais font 2 h 30.
3. **Préparer à part.** Chaque lot suivant attend dans son propre enregistrement git. On verse un lot, on l'essaie, on le livre.
4. **Essayer en cascade**, arrêt au premier étage qui rate, reprise au même étage :

| Étage | Question | Ordre de grandeur |
|---|---|---|
| 1 | Le programme se lit sans erreur ? | secondes |
| 2 | Ce qu'on vient de faire marche ? | une à quelques minutes |
| 3 | Ce qui y est relié marche encore ? | quelques minutes |
| 4 | L'essentiel : démarrer, enregistrer, reprendre, les gestes de base | un quart d'heure au plus |
| 5 | Tout le reste, derrière, une fois par version | sans faire attendre |

5. **Trier les ratés.** Bloquent : plantage, données abîmées, programme qui ne démarre pas, parcours qu'on ne peut plus finir. Le reste est noté pour la version de son sujet, et dit à la livraison.
   Un raté n'est pas toujours un bug : si le programme a changé exprès, c'est l'essai qu'on met à jour, dans le même enregistrement. S'il ne vérifie plus rien d'utile, on le retire et on écrit pourquoi.
6. **Laisser la machine travailler.** Un script lance, note et rejoue une fois les ratés. Personne n'attend devant. On lit la liste à la fin.
7. **Annoncer la durée avant de lancer.** Au-delà de 30 minutes, chercher d'abord quoi couper.
8. **Écrire la fiche REX** et choisir une seule chasse pour la version suivante.

## Trouver ce qui est relié (étage 3)
- Qui appelle le fichier changé, qui lit les mêmes données, quel essai les ouvre : par un outil ou une recherche dans le code, pas de mémoire.
- Un nom fabriqué pendant l'exécution échappe à la recherche. L'étage 5 est là pour ça : un raté qu'il trouve seul est un lien à ajouter.
- Preuve que la cascade voit juste : remettre une faute exprès. L'étage 2 ou 3 doit la trouver.

## Ce qu'on a mesuré, et ce qu'on ne sait pas encore
Jeu Godot qui charge une ville, fixe 4 cœurs, 8 fils, 27/12/2026.
- **Mesuré** (durées d'un passage déjà fait) : 105 essais, 3,8 h de calcul, soit environ 1 h 55 en deux moitiés côte à côte. Dans une série complète, monter tous les appartements prend 63 min et parcourir les rues 34 min.
- **Estimé** : 15 essais essentiels, environ 15 min avant de décider, au lieu d'environ 1 h 55.
- **Pas encore prouvé** : le gain de la cascade entière. À remplir après la première version livrée avec elle : durée du lot posé à la livraison, essais joués, bugs trouvés seulement à l'étage 5.
