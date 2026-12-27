---
name: lean-token-web
description: Supplément de lean-token pour le web et les applications, surtout C#/.NET avec Angular et PHP avec MySQL. À charger quand toute la série d'essais repart à chaque petite modification, que la compilation ou la base d'essai fait attendre, ou qu'on cherche quels essais relancer après un changement. Pour les tokens, les agents et les essais en général, utiliser lean-token.
---

# Lean Token, supplément web

La méthode est dans `lean-token` : mesurer, changer une seule chose, prouver. Ici, une commande pour ne pas relancer cent fois les mêmes essais. Le skill `lean-token` doit être installé à côté.

**En essai.** Éprouvé sur de petits projets fictifs, pas encore sur une vraie application. Commencer sur une copie.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/devrapide" -p DOSSIER_DU_PROJET essais
```

| Commande | Ce qu'elle fait |
|---|---|
| `mesure` | Où part le temps : compilation, base, écrans, essais un par un |
| `essais --liste` | Dit ce qui serait lancé et pourquoi, sans rien lancer |
| `essais` | Lance seulement les essais reliés au changement ; au moindre doute, tout |
| `essais --tout` | Toute la série. **Avant chaque livraison, toujours** |
| `cote-a-cote` | Toute la série, en parallèle selon la machine |
| `veille` | Relance les bons essais à chaque fichier enregistré |
| `base prepare`, `remet`, `arrete` | Une base d'essai jetable, jamais la vraie |
| `bilan` | Avant / après, même décevant |

**Dans l'ordre** : `essais --liste`, vérifier que le choix a du sens, `essais` pendant le travail, `essais --tout` avant de livrer, puis `base arrete` pour ne rien laisser ouvert.

## Ce qui est prouvé, ce qui ne l'est pas
- **C#/.NET, PostgreSQL, Angular** : sur un projet fictif, 34 fautes remises exprès, toutes vues par `essais` comme par la série complète. La dernière série de fautes a été coupée avant la fin.
- **PHP, MySQL** : le bon sujet est choisi pour 30 fautes sur 30, mais **aucun essai PHP n'a tourné**.
- **Sur une vraie application C#/Angular (702 fichiers d'essais), aucun gain** : 11 changements passés rejoués le 27/12/2026, 11 fois « tout relancer », après environ 20 s de calcul. Aucune faute cachée, mais rien d'épargné : l'outil voit trop de liens, surtout vers les migrations de la base.
- **Le gain de temps n'est donc pas prouvé.** Sur le projet fictif aussi, trop d'écart entre les passages. Commencer par `essais --liste` : s'il répond toujours « TOUT », ne pas s'en servir.
- Linux, Python 3.9 ou plus. Les outils du projet (.NET, Node, PHP, base) doivent déjà être là : s'il en manque un, demander, ne rien installer.

## Pièges
- Un lien que l'outil ne voit pas (appel par un nom fabriqué, réglage lu au démarrage) peut faire oublier un essai. C'est pour ça que la série complète reste obligatoire.
- Jamais sur une base réelle, jamais avec de vrais mots de passe.
- Après avoir touché aux scripts : `python3 "${CLAUDE_SKILL_DIR}/scripts/verifier.py"`.

Par Dorian Boyer, licence MIT.
