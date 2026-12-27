---
name: lean-token-qualite
description: Supplément de lean-token pour la qualité et l'amélioration continue. À charger quand on a un fichier de mesures ou de défauts et qu'on demande un Pareto, un TRS, une carte de contrôle, un Cp ou Cpk, ou un R&R d'un moyen de mesure, quand on prépare un DMAIC ou un A3 avec des chiffres, ou quand il faut savoir si un essai ou un contrôle prouve vraiment quelque chose. Le programme calcule, l'IA explique, la personne décide. Pour les tokens, les agents et les 5 pourquoi, utiliser lean-token.
---

# Lean Token, supplément qualité

**Le programme calcule, l'IA explique, la personne décide.** Ne jamais refaire ces calculs de tête, ne jamais compléter une donnée qui manque. Le skill `lean-token` doit être installé à côté.

**En essai.** Juste sur des exemples publiés, pas encore éprouvé sur un vrai chantier.

| Question | Commande (dans `${CLAUDE_SKILL_DIR}/scripts/`) |
|---|---|
| Par quoi commencer ? | `python3 pareto_trs.py pareto defauts.csv --cause cause --quantite nombre` |
| Où part le temps de la machine ? | `python3 pareto_trs.py trs postes.csv` |
| Peut-on croire la mesure ? | `python3 rr.py etude.csv --tolerance 0.5` |
| Le processus est-il stable ? | `python3 carte_capabilite.py mesures.csv --valeur diametre --groupe prelevement` |
| Tient-il la tolérance ? | la même, avec `--mini 9.9 --maxi 10.1` |

Le CSV vient d'Excel tel quel (point-virgule, virgule ou tabulation ; virgule ou point décimal), noms de colonnes en première ligne. Le TRS demande ces colonnes : `requis_min`, `arrets_min`, `cycle_ideal_s`, `pieces`, `rebuts`. Le R&R : `piece`, `operateur`, `mesure`.

**Dans l'ordre** : la mesure (R&R), puis la stabilité (carte), puis la capabilité (Cp/Cpk). Un Cpk sur une mesure douteuse ou un processus instable ne veut rien dire.

## Lire la réponse
- **REFUSÉ** (code 2) : une donnée manque ou se contredit, la ligne est donnée. La faire corriger à la source.
- **PAS STABLE** (code 3 si une tolérance est donnée) : pas de Cp/Cpk. Chercher ce qui s'est passé à ces points-là, ne pas les effacer pour faire passer le calcul.
- **À regarder**, **FRAGILE**, **ATTENTION** : le répéter à la personne, avec le chiffre.
- Dire ce que le chiffre montre, puis ce qu'il ne montre pas. Un Pareto dit où regarder, pas pourquoi. La cause vient du terrain, et la décision revient à la personne.

## Pièges
- **TRS** : le total est pondéré par le temps, jamais la moyenne des TRS. Performance au-dessus de 100 % : le cycle idéal ou les arrêts sont faux. `requis_min` ne compte ni les pauses ni les arrêts prévus : dire la règle choisie avant de comparer deux ateliers.
- **Pareto** : « net » veut dire que la première cause pèse au moins une fois et demie une part égale. C'est une règle à nous, pour attirer l'œil. Compter en nombre, en coût ou en temps change l'ordre. Demander lequel compte.
- **Cp/Cpk ou Pp/Ppk** : le premier prend la variation à court terme, le second la variation globale. Toujours dire lequel. Les deux supposent une répartition en cloche, que le programme ne contrôle pas.
- **Groupes** : des pièces prises à la suite, un nom par prélèvement, dans l'ordre du temps. Mélanger deux machines cache le problème.
- **Fausse alarme** : sur 25 points, un processus stable est refusé à tort environ 1 fois sur 10 (valeurs une par une) ou 1 fois sur 5 (groupes de 5). Un signal demande une recherche, ce n'est pas une preuve.
- **Silence** : avec 25 valeurs une par une, un décalage d'un écart type passe inaperçu 7 fois sur 10. « Aucun signal » n'est pas « rien n'a bougé ».
- **R&R** : prendre des pièces qui couvrent toute la variation normale. Des pièces trop semblables donnent un mauvais R&R à un bon appareil.
- Données d'entreprise : rester en local, retirer les noms des personnes avant de montrer un résultat.

## Contrôler le contrôle
Avant de dire « prouvé », « bon » ou « refusé », lire [rex.md](references/rex.md) : onze erreurs vécues et cinq questions.
- **Celui qui est jugé ne choisit ni les fautes ni les essais.** Un programme pose les fautes, et quelqu'un d'autre essaie avec de vrais fichiers.
- **Un essai qui varie tout seul est un mauvais appareil de mesure.** Rejouer l'état d'avant avant d'accuser le changement.
- **Regarder quel contrôle refuse**, pas seulement « refusé ». Écrire d'après ce qui est là, pas d'après ce qu'on voulait faire.

## Ce qui est prouvé, ce qui ne l'est pas
- Les calculs ont été comparés une fois aux exemples publiés par le NIST, Minitab, SAS, JASP, qcc et oee.com : ils les retrouvent (Python 3.12).
- Les essais livrés utilisent nos propres exemples, inventés. À la première version, ils voyaient 349 fautes sur 375 posées par programme ; les autres ont été jugées sans effet. Une relecture en jouant l'utilisateur a ensuite trouvé cinq défauts que ces essais ne cherchaient pas, corrigés. À relancer après toute modification : `python3 "${CLAUDE_SKILL_DIR}/essais/verifier.py"`.
- **Pas prouvé** : le gain de temps ou de tokens, et l'usage sur de vraies données.
- **Pas fait** : dessins de cartes, cartes aux attributs (p, np, c, u), groupes de tailles différentes ou de plus de 10, étude R&R emboîtée, répartition qui n'est pas en cloche.

## Quand aller ailleurs
- 5 pourquoi, DMAIC et A3 : `lean-token`, fiches `references/dmaic.md` et `references/methodes.md`.
- 8D, AMDEC, plan de contrôle, audit : [Quality-Engineering-Skills](https://github.com/rbraga01/Quality-Engineering-Skills), licence MIT, des fiches sans calcul.
- Ce que ces programmes ne font pas : [mfgQC](https://github.com/cjbrant/mfgQC), licence MIT. Il demande d'installer pandas, SciPy et d'autres : demander d'abord.

Par Dorian Boyer, licence MIT.
