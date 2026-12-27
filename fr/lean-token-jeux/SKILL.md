---
name: lean-token-jeux
description: Supplément de lean-token pour les jeux vidéo et la 3D, surtout Godot 4. À charger quand un jeu s'ouvre lentement, que l'image saccade, qu'une foule ou la physique coûte trop cher, quand on essaie un jeu sans image, quand on modélise un objet ou un bâtiment du grossier vers le détail, qu'un geste rate selon l'endroit, ou que quelqu'un joue pendant qu'on corrige. Pour les tokens, les agents et les essais en général, utiliser lean-token.
---

# Lean Token, supplément jeux

La méthode est dans `lean-token` : mesurer, changer une seule chose, prouver. Ici, seulement ce qui est propre aux jeux. Lire une seule fiche, celle du problème.

- Projet **Godot** (un fichier `project.godot`) : lire la fiche du problème, pas les quatre. [Ouverture](references/godot-ouverture.md), [graphismes](references/godot-graphismes.md), [foule et physique](references/godot-foule-physique.md), [essais](references/godot-essais.md).
- **Fabriquer** un bâtiment, un objet, une arme ou un véhicule : [modeliser.md](references/modeliser.md).
- **Régler un geste** qui rate selon l'endroit (grimpe, prise, abri) : [petit-morceau.md](references/petit-morceau.md).
- **Trop de copies, ou quelqu'un joue pendant qu'on corrige** : [en-direct.md](references/en-direct.md).
- **Trouver les défauts** d'une animation, d'un contact ou d'une cinématique : [plusieurs-cameras.md](references/plusieurs-cameras.md).

Les scripts généraux cités dans ces fiches (`ou-passe-le-temps.py`, `file-places.py`, `plusieurs.py`…) sont dans `lean-token/scripts/`. Ici : `scripts/godot/`, `scripts/en-direct/` et `atelier-objet.py`, le seul qui demande NumPy et Pillow ; il exécute le fichier `.py` qu'on lui donne. `verifie.py` ne les contrôle pas.

Par Dorian Boyer, licence MIT.
