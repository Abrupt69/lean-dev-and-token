# Contrôler le contrôle : ce que nos REX nous ont appris

À lire avant de dire « prouvé », « bon » ou « refusé ». Tout vient de deux chantiers réels, un gros logiciel et ce skill. Mesuré, sauf mention. Les erreurs de méthode (agents, sessions, versions) sont dans `lean-token`, fiche `references/deja-paye.md`.

| Ce qui s'est passé | Ce que ça montre | Faire |
|---|---|---|
| 13 fautes choisies par l'IA : 13 vues. 375 fautes posées par un programme : 261 vues | on se note soi-même quand on choisit les fautes et les essais | faire poser les fautes par un programme, puis boucher les trous (ici, 349 sur 375) |
| Tous les essais bons, et cinq défauts trouvés en quelques minutes d'usage, dont « 1,5 » lu « 1 » sans rien dire | un essai surveille ce que le programme fait, pas ce qu'il aurait dû faire | faire essayer par quelqu'un qui ne l'a pas écrit, avec des fichiers tels qu'ils arrivent |
| Exemples aux chiffres trop ronds : multiplier ou diviser par 1 donne pareil | une erreur peut se cacher dans l'exemple | au moins un exemple sans 0 ni 1 |
| Personne ne vérifiait le numéro du point signalé | un bon total peut montrer la mauvaise ligne | vérifier où, pas seulement combien |
| Nos exemples seuls ne disent pas si la formule est la bonne | on peut se tromper deux fois pareil | un résultat publié pour la formule, nos exemples pour les essais |
| Une pièce cassée exprès était refusée, mais par un essai tiré au sort | un refus par hasard ne prouve rien | regarder **quel** contrôle refuse, et pourquoi |
| Des contrôles variaient tout seuls : de bons lots refusés pour rien | c'est un R&R raté, appliqué à un essai | rejouer aussi l'état d'avant, plusieurs fois, avant d'accuser le changement |
| Un défaut visible arrêté par une photo avant / après, par aucun essai | ce qui se voit se contrôle à l'œil | une image regardée, en plus des chiffres |
| Le compte rendu annonçait un morceau jamais posé : la pose avait refusé, la suite avait continué | on a décrit l'intention, pas le résultat | une étape qui refuse arrête tout ; écrire d'après ce qui est là |
| Des essais classés « en avance » étaient en retard | une cause supposée passe pour un fait | chercher l'historique avant de classer |
| Un coût annoncé dix fois plus petit que d'habitude, mais sur un travail déjà à moitié fait | deux chiffres justes, une comparaison fausse | comparer le même travail, ou le dire à côté du chiffre |

## Avant de dire « prouvé »
1. La formule retrouve un résultat publié.
2. Les essais voient des fautes posées par un programme.
3. Quelqu'un d'autre s'en est servi, avec de vrais fichiers mal rangés.
4. On sait quel contrôle a refusé, et il refuse encore si on recommence.
5. Ce qui n'est pas vérifié est écrit à côté.

**Limite** : deux chantiers, une seule équipe. Ce sont des repères, pas des lois.
