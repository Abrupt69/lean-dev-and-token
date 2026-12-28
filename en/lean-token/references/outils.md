# The tools in detail, and the measured gains

Read it for an option, an exit code or a limit. Paths start from the `scripts/` folder.

## The scripts
Python 3.8 or later, no dependencies, tried on Linux only. `--help` gives all the options. The command comes after `--`.

Words in capitals are yours to replace: `HEURES` hours, `EXPR` expression, `nom` or `NOM` name, `CHEMIN` path, `MOTIF` pattern, `ERREUR` error text, `MO` megabytes, `S` seconds, `D` folder, `F` or `LISTE.txt` file, `C` file or folder produced, `CMD` command, `N` a number, `M` minutes.

| Script | Usage | Good to know |
|---|---|---|
| `ou-passe-le-temps.py` | `SOURCES... [--jours N or --depuis HOURS] [--essais EXPR] [--regle "nom=EXPR"] [--longues N]` or `--note F.tsv -- CMD` | Read-only, except `--note`, which runs the command and returns its code. « Dort ou attend »: with `--note` only, not on Windows. The output shows commands: read it before sharing it. |
| `deja-bon.py` | `NOM [--dep CHEMIN]... [--exclut MOTIF] [--env NOM] [--attendu FINI] [--interdit ERREUR] [--perime HEURES] [--exact] [--tout] -- CMD` | `--tout` (or `TOUT=1`) reruns everything: for delivery. Texts are matched to the letter, including case. Does not see databases, network or time. Above 20 MB, size and date only, unless `--exact`. |
| `file-places.py` | `[--groupe NOM] [--places N] [--libre MO] [--ecart S] [--ressource NOM] [--seul] [--patience S] [--duree S] [--dossier D] -- CMD` or `--etat` | Code 75: never started. Code 124: stopped. No Windows without WSL. |
| `poids.py` | `mesure NAME -- CMD` or `combien NAME [--reserve MB] [--jeu]` or `garde MB [--reserve MB] [--minutes N] -- CMD` (guard: refuses with 3, low memory 4, too long 5) | Memory: the highest of the last 10 runs + 20%. Duration: the average. Keeps 2000 MB for the person. `--jeu`: someone is playing. Code 1: no room. Linux only. Not connected to `file-places.py` yet. |
| `devis.py` (estimate) | `LOG.jsonl --duree MIN [--tokens M] [--genre KIND] [--takt M] [--prix P] [--transcriptions FOLDER] [--json]` or `LOG.jsonl --bilan` or `LOG.jsonl --projet [--prix P] [--kwh P]` | Read-only. One line per task: `nom` (name), `debut` (start), `fin` (end), `idee` (first guess in minutes, never touched again), and if possible `refus` (refusals), `idee_tokens`, `tokens`, `genre` (kind), `devis` (the range announced). `atelier/une-tache.py` writes it by itself. A break counts as actual time. `--bilan`: early, on time (within 10%) or late, and expected cost against actual. Under 5 tasks, low confidence. Code 1: above takt. Code 2: no past, so no estimate. |
| `plusieurs.py` | `[-j N] [--libre MO] [--duree S] [--attendu FINI] [--interdit ERREUR] [--stop] [--nettoie] [--journaux D] LISTE.txt` or `-- "cmd 1" "cmd 2"` | List: `nom :: commande` (name :: command), one per line. Gives `ESSAI_PLACE` and `ESSAI_DOSSIER` to each. Code 0 if all passed. |
| `avant-apres.py` | `--avant CMD --apres CMD [--passages N] [--chauffe N] [--prepare CMD] [--sortie-identique] [--produit-avant C --produit-apres C] [--lancements N --minutes M] [--journal F]` or `--durees-avant F --durees-apres F` | Code 0: faster. 1: not proven. 3: different result or not comparable. 4: a command failed. |
| `cout-par-tache.py` | `TACHES.jsonl TRANSCRIPT_FOLDER... [--reprise "B=A"] [--json]` | Read-only. One line per task: `nom` (name), `debut` (start), `fin` (end), and `abandon` or `reprise_de` (repairs which task). Also gives the scrap rate and the share of tasks right first time. Unrelated work done at the same time is counted too: give the project's folder only. Code 2: no answer possible. |
| `ou-partent-les-tokens.py` | `./TRANSCRIPT_FOLDER... [--jours 7] [--json]` | Read-only. Reread or written, agents or main session, per day. Says where it goes, not whether it was useful. |
| `ce-qui-reste.py` | `[GIT_FOLDER] [--jours 30] [--ext .py,.ts] [--sans PATTERN] [--json]` | Read-only. Lines written, still there or overwritten since. Does not see what is redone before a commit. |
| `vieilles-sorties.py` | `FOLDERS... [--jours 7] [--gros 8000] [--json]` | Read only. Estimate: 1 token = 3.5 characters, images not counted. Code 2: nothing to count. |
| `memoire-perdue.py` | `FOLDERS... [--jours N] [--json]` | Read only. Without `--jours`: the whole history. Counts the context written again instead of reread. The model's public price, hard-coded: check again if the list changes. Code 2: nothing to count. |
| `antiseche.py` | `cherche "QUESTION" [-n N]`, `verifie ANSWER.md`, `etat`, `nouvelle NAME --source S`, and `[--fiches FOLDER]... [--en]` | Compares the quoted text with the card, not with the original source. Code 1: nothing found, false evidence or card to redo. Code 2: no card. Code 3: no evidence quoted. A line saying "assumed" or "computed" is not judged on its figures. |
| `verifie.py` | no option, or the name of a tool | Checks the other ten. Run it on a new machine or after touching a script. |


## Real gains, on a Godot game that loads a city
Medians, same test results on both sides. Measured by the author of each part, before everything was merged; the last row, on the merged version. The real gain will be measured at the end of development. Another project will gain more or less: measure, do not promise these figures.

| What | Before | After | Runs | Hardware, date |
|---|---|---|---|---|
| Open a whole city, headless: computed data kept on disk | 13.2 s | 3.2 s | 3 | 6-core laptop, 24/12/2026 |
| Open only the useful piece, without what only the eye needs | 14.3 s | 0.96 s | 3 | 6-core laptop, 24/12/2026 |
| The shortest player test: empty arena instead of the city | 16.4 s | 3.3 s | 3 | 6-core laptop, 24/12/2026 |
| Three tests: one opening instead of three, lighter start | 62.7 s | 11.1 s | 3 | 4-core desktop, 24/12/2026 |
| A door test, empty arena instead of the village: **no gain** | 13.9 s | 14.0 s | 3 | 6-core laptop, 24/12/2026 |
| 13 everyday game tests, sum of their durations, lighter start | 298 s | 173 s | 1 | 6-core laptop, 24/12/2026 |
