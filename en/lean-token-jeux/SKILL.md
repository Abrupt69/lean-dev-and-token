---
name: lean-token-jeux
description: Supplement to lean-token for video games and 3D, mostly Godot 4. Load it when a game opens slowly, the image stutters, a crowd or physics costs too much, when testing a game without a display, when modelling an object or a building from rough to detailed, when a movement fails depending on the place, or when someone plays while you fix. For tokens, agents and tests in general, use lean-token.
---

# Lean Token, games supplement

The method is in `lean-token`: measure, change one thing, prove. Here, only what is specific to games. Read a single sheet, the one for your problem.

- **Godot** project (it has a `project.godot`): read the sheet for your problem, not all four. [Startup](references/godot-ouverture.md), [graphics](references/godot-graphismes.md), [crowds and physics](references/godot-foule-physique.md), [tests](references/godot-essais.md).
- **Building** a building, an object, a weapon or a vehicle: [modeliser.md](references/modeliser.md).
- **Tuning a movement** that fails depending on the place: [petit-morceau.md](references/petit-morceau.md).
- **Too many copies, or someone plays while you fix**: [en-direct.md](references/en-direct.md).
- **Finding the defects** of an animation, a contact or a cutscene: [plusieurs-cameras.md](references/plusieurs-cameras.md).

The general scripts mentioned in these sheets (`ou-passe-le-temps.py`, `file-places.py`, `plusieurs.py`…) are in `lean-token/scripts/`. Here: `scripts/godot/`, `scripts/en-direct/` and `atelier-objet.py`, the only one that needs NumPy and Pillow; it runs the `.py` file it is given. `verifie.py` does not check them.

By Dorian Boyer, MIT licence.
