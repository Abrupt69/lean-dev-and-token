# The tools, the figures, the limits

*[Français](OUTILS.md)* · [Back to the story](STORY.md)

## What it does
- **Measure** where the time goes before touching anything.
- **Choose** what to fix from the measurement: slow startup, tests replayed for nothing, everything loaded to test one thing, one test at a time, idle waiting, the full suite after every small edit.
- **Prove** the gain: alternating runs, same result, and a fault put back on purpose that must be caught.
- **Stop** when there is nothing left to gain, and say so.

## Who it is for
- **Any project run with an AI**: software, website, data, documents, research. That is `lean-token`. It was born on a video game and no longer depends on it.
- **Games and 3D**, mostly Godot 4.7: a separate supplement, `lean-token-jeux`.
- **Websites and applications**, C#/Angular and PHP: a supplement **on trial**, `lean-token-web`.
- **Quality and continuous improvement**: a supplement **on trial**, `lean-token-qualite`. From a table saved as CSV: Pareto, OEE, control chart, Cp/Cpk, gage R&R. The program calculates, the AI explains, the person decides. The programs answer in French. Not yet tried on real data.
- Limit: we have only tried it on a game and on small projects made for the purpose. Feedback from another trade is welcome.

## Install
Download this repository, open a terminal in its folder, then:
```bash
mkdir -p ~/.claude/skills
cp -r en/lean-token ~/.claude/skills/
python3 ~/.claude/skills/lean-token/scripts/verifie.py
```
The third line checks the tools on your machine, in about a minute. The French version is in `fr/lean-token`: pick one or the other, they share the same name. The scripts print their messages in French in both.

For a game, add the supplement: `cp -r en/lean-token-jeux ~/.claude/skills/`.

For quality: `cp -r en/lean-token-qualite ~/.claude/skills/`, then `python3 ~/.claude/skills/lean-token-qualite/essais/verifier.py` to check it.

Then, in Claude Code: `/lean-token`, or simply "the tests take too long".

## The tools
They also work without Claude, from `en/lean-token/scripts/`. Python 3.8 or later, on Linux. `--help` lists the options, in French.

| Tool | What it does | Example |
|---|---|---|
| `ou-passe-le-temps.py` | Where the time goes, from agent transcripts or a list of durations | `python3 ou-passe-le-temps.py TRANSCRIPT_FOLDER --depuis 24` |
| `deja-bon.py` | Skips a passed test when nothing it depends on has changed | `python3 deja-bon.py maths --dep src --attendu DONE -- python3 tests/maths.py` |
| `file-places.py` | A queue with several slots, based on free memory | `python3 file-places.py --places 2 --duree 60 -- python3 tests/maths.py` |
| `poids.py` | Remembers how much memory a test takes and says how many can start together (Linux) | `python3 poids.py combien my-test` |
| `plusieurs.py` | Several tests at once, with a correct exit code | `python3 plusieurs.py -j 3 --attendu DONE -- "python3 tests/a.py" "python3 tests/b.py"` |
| `avant-apres.py` | Says whether the speedup is real and the result unchanged | `python3 avant-apres.py --avant "python3 old.py" --apres "python3 new.py" --sortie-identique` |
| `ou-partent-les-tokens.py` | Reread or written, agents or main session, day by day | `python3 ou-partent-les-tokens.py ./TRANSCRIPT_FOLDER` |
| `memoire-perdue.py` | What waiting costs: context paid again once the cache has expired | `python3 memoire-perdue.py ./TRANSCRIPT_FOLDER --jours 7` |
| `vieilles-sorties.py` | How much of what is reread comes from old command outputs, plus repeated and failed calls | `python3 vieilles-sorties.py ./TRANSCRIPT_FOLDER` |
| `ce-qui-reste.py` | Which written lines are still there, and which were overwritten | `python3 ce-qui-reste.py GIT_FOLDER` |
| `cout-par-tache.py` | What a finished task really costs, rework included | `python3 cout-par-tache.py TASKS.jsonl TRANSCRIPT_FOLDER` |
| `devis.py` | Announces the likely time, cost and quality of a task, from those already finished | `python3 devis.py LOG.jsonl --duree 40` |
| `antiseche.py` | Finds the right passage in cards, then checks that each quoted piece of evidence exists | `python3 antiseche.py --en verifie ANSWER.md` |
| `verifie.py` | Checks the general tools | `python3 verifie.py` |
| `atelier-objet.py` | Draws a cube-based object from four angles, without a game engine. Needs NumPy and Pillow | `python3 atelier-objet.py atelier-exemple.py --etape 1` |

`atelier-objet.py` and the Godot tools are in the supplement, `en/lean-token-jeux/scripts/`. Tried with 4.7.2, headless.

| Tool | What it does | Example |
|---|---|---|
| `profil.py` | The most expensive GDScript function, and what caused the worst frame | `python3 profil.py -- timeout 60 godot --headless --path PROJECT --quit-after 1200` |
| `duree_scripts.gd` | Script compile time, and which scripts are broken | `godot --headless --path PROJECT -s /path/duree_scripts.gd -- res://main.gd` |
| `banc_jolt.gd` | The cost of physics alone | `godot --headless --fixed-fps 60 --path PROJECT -s /path/banc_jolt.gd -- corps=30` |
| `mesure_images.gd` | Median, 99% and worst frame | `var r = await meter.releve(10.0, "street")` |
| `profil_essai.gd` | Reduced rendering for tests | `ProfilEssai.pose(get_viewport(), environment, sun)` |
| `maillage_ombre.gd` | Shadow mesh for models built by code | `MaillageOmbre.pose(mesh)` |
| `maillage_ombre_controle.gd` | Checks the previous one | `godot --headless --path PROJECT -s res://maillage_ombre_controle.gd` |

## The workshop
In [`atelier/`](atelier). They print in French.

| Tool | What it does | Example |
|---|---|---|
| `une-tache.py` | One open task at a time, enforced by a git hook. A task ends only if its test passes | `python3 une-tache.py installe` |
| `alarme.py` | Reads Claude Code transcripts and warns: too many agents, same task relaunched, unusual spending. Exit code 1 if it rings | `python3 alarme.py --histoire` |
| `gain-possible.py` | Estimates, on the past week, what shorter sessions would have saved. `REPRISE`: what a restart costs, in tokens | `REPRISE=60000 python3 gain-possible.py ./TRANSCRIPT_FOLDER` |

`une-tache.py` keeps its history in `.git/une-tache.histoire.jsonl`, which `cout-par-tache.py` reads. The alarm recognises a relaunched task by its name, so it is approximate; its thresholds are ours, set them with `SEUIL_AGENTS`, `SEUIL_REPRISES` and `SEUIL_RYTHME`.

## Update, 2026-12-26: what it gave in real work
Two days of development after adopting the skill, on the same game. Read by `ou-passe-le-temps.py` in **290 agent logs**: 169 before, 121 after.

| | Before | After | Difference |
|---|---|---|---|
| Average length of a test, queue included | 81 s | 55 s | **32% less** |
| Share of time spent in tests | 44% | 21% | **halved** |
| Number of tests run | 2,978 | 3,131 | we did not check less |
| Hours of tests | 67.0 h | 47.8 h | 19 h less, for 153 more tests |
| Share of time waiting and doing nothing | 24% | 25% | **no gain** |
| Median test | 3.3 s | 6.6 s | **longer** |

At the old average, the 3,131 tests would have taken 70 h instead of 48: about **22 h of tests avoided, summed over all agents** (they work in parallel: this is not 22 h on the clock).

This is not a controlled experiment: the work was not the same before and after. Waiting did not move at all: that is the next thing to fix.

**Four new methods**

| Method | Before | After | Evidence |
|---|---|---|---|
| Mark instead of exploring, all the roofs of a district | about 2 h 14 | 143 s | before extrapolated, after measured once |
| Change a script in the open game, from one machine to another | close, reopen (28 s until the player stands), walk back | 13 s, without moving | one run of each |
| Tune a movement on a small piece of the real scenery | one picture, one case | 90 cases and 5 settings in 50 s | measured, no figure for "before" |
| One scene filmed by six cameras at once | six renders | one 3-minute render | gain not measured |

And a box inside the game: the player types what is wrong, the agent receives the sentence with a picture of the view, fixes it, and the game changes before their eyes. All in [en-direct.md](en/lean-token-jeux/references/en-direct.md).

## Our before / after, test by test
Measured by us on 24 December 2026, on a Godot 4.7.2 game that loads a whole city. Laptop: 6 cores, mid-range mobile graphics card. Desktop: 4 cores, fast desktop graphics card. Median of three runs unless stated. Each figure was measured by its author on their own part, before everything was merged. The full report will come at the end of the game's development.

| What | Before | After | Machine |
|---|---|---|---|
| Opening the city for a headless test, geometry kept on disk | 13.2 s | 3.2 s | laptop |
| Same, loading only a piece of the city without what only the eye needs | 14.3 s | 0.96 s | laptop |
| The shortest player test: whole city, then empty arena | 16.4 s | 3.3 s | laptop |
| Three city tests: three openings, then a single lighter one | 62.7 s | 11.1 s | desktop |
| 13 everyday game tests, sum of their durations, three at a time on both sides (one run) | 298 s | 173 s | laptop |
| A door test bench, village then empty arena: **no gain** | 13.9 s | 14.0 s | laptop |

These are test durations, not frames per second: we did not measure how smooth the game is on screen. Your numbers will differ. The full story, failures included, is in [EXPERIENCE.en.md](EXPERIENCE.en.md).

## Limits
- Tried on Linux only. macOS: not tried. Windows: use WSL.
- The Godot sheets target 4.7. Version 4.8 came out on 10 December 2026: nothing has been checked against it.
- `profil.py` reads an internal protocol of Godot 4.7.2. It may break with the next version.
- Several graphics leads have no gain measured by us. The sheets say so each time.
- `ou-passe-le-temps.py` sorts commands by keywords, so it is approximate. Its output shows commands: read it before sharing it.
- A lighter test does not see everything. The full test, in the real game, is still required before shipping.

In the sheets, **measured** means by us, **documented** means in official documentation, **reported** means said by someone else.

## Sources
Nothing is copied: ideas are redone our own way and each sheet names its pages. Licences and latest versions read in the repositories on 24 December 2026.

| Source | What we took from it | Licence | Version |
|---|---|---|---|
| [Godot](https://github.com/godotengine/godot) | Reading the engine code | MIT | 4.7.2, used for our tests; latest: 4.8 |
| [Godot documentation](https://docs.godotengine.org/en/4.7/) | Settings, limits, advice | CC BY 3.0 | 4.7 |
| [godot-benchmarks](https://github.com/godotengine/godot-benchmarks) | Tracking measurements over time | MIT | no published release |
| [gdharness](https://github.com/Aureliolo/gdharness) | Long tests first, a kept-open game replaced when it slows down | MIT | 1.4.60 |
| [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Headless tests | Apache-2.0 | 3.1.0 |
| [Hill-Climb](https://github.com/Bil0000/Hill-Climb) | Keep a step only if the measurement is better | MIT | 1.1.0 |
| [Google Benchmark](https://github.com/google/benchmark) | Interleaving runs to reduce variance | Apache-2.0 | 1.10.0 |
| [Godot Jolt](https://github.com/godot-jolt/godot-jolt) | A user report on bodies with many shapes | MIT | 0.16.0 |
| [Unreal Engine documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/designer-01-project-setup-and-level-blockout-in-unreal-engine), [80 Level](https://80.lv/articles/building-weapons-and-props-for-games), [GDC Vault](https://www.gdcvault.com/play/1022141/) | Blockout before details; large crowds | all rights reserved, only cited | pages read on 24 December 2026 |

## Licence
[MIT](LICENSE).
