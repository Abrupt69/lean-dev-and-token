<h1 align="center">Lean Dev and Token</h1>

<p align="center"><b>A token saved is not always a token well used.</b><br>
The lean method, from the factory floor: develop faster and spend fewer tokens.<br>
Free skills for <a href="https://code.claude.com/docs">Claude Code</a>, in English and French.</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/banniere-en-sombre.svg">
  <img src="images/banniere-en-clair.svg" alt="A tangled line becomes a straight line with seven steps: queue, snapshot, before, change, after, enter, done" width="100%">
</picture>

<p align="center"><a href="#get-started">Get started</a> · <a href="#the-four-skills">The skills</a> · <a href="#the-method">The method</a> · <a href="SUMMARY.md">In one page</a> · <a href="STORY.md">The story</a> · <a href="LISEZMOI.md">Français</a></p>

One person was building a video game with two AIs. At first, it moved fast. Five days later, every step cost more, and one version never got finished. So we measured where the money was going:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/chiffres-en-sombre.svg">
  <img src="images/chiffres-en-clair.svg" alt="82% of the cost is context loaded or reread; an agent costs 4.3 times more after five days; 28% of the cost is paid twice, because of waiting" width="100%">
</picture>

The cause was not the model. **Nothing stopped us from starting something new before finishing what was open.** So we turned our rules into programs. [Read the story and the numbers](STORY.md)

## Factory methods, applied to an AI

Before buying a second machine, a good factory checks how well the first one is running. We did the same with tokens: find the waste, find its cause, and block it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/usine-en-sombre.svg">
  <img src="images/usine-en-clair.svg" alt="Before, over 7 days: 25% of the cost paid twice. Since, over the first 16 hours: under 1%" width="100%">
</picture>

**First numbers, still rough** (27 December 2026):

| | Before, 7 days | Since, first 16 hours |
|---|---|---|
| Cost paid twice, after a wait | 25% | under 1% |
| Time spent waiting | 25% | close to 0% |
| Tokens saved (estimate) | | 3 to 24% |

Read these numbers with caution: the count is partial, and we have also launched far fewer agents since, which explains most of the drop. So 24% is the high estimate; comparing like with like, the saving is about 3%. Quality is not included yet.

### The OEE of a token

Everyone counts the tokens they save. But a token saved is not always a token **well used**: skip a useful check, and you may have to redo the work. Factories have a metric for this: OEE (overall equipment effectiveness), the share of planned time a machine spends making good parts. We adapted it to AI: the share of spending that did real work. [Explained without jargon, in one page](SUMMARY.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/cent-en-sombre.svg">
  <img src="images/cent-en-clair.svg" alt="Out of 100 tokens paid for: before, at best 73 did real work; since, at best 97" width="100%">
</picture>

The three rates are multiplied, so a single bad one drags the whole result down.

| **Yield = M × L × Q** | The question | Before | Since |
|---|---|---|---|
| **M**, memory | Was context paid again after a wait? | 75% | 99% |
| **L**, length | Are sessions the right length? (estimated) | 97% | 97% |
| **Q**, quality | Did the work hold up? | not measured | not measured |
| **M × L** | The yield, without quality | **73%** | **97%** |

Until quality is measured, 97% is a ceiling, not our OEE: if 10% of the work had to be redone, it would drop to 87%. And as noted above, M rose mostly because we launched almost no agents. [How it is calculated](en/lean-token/references/formule.md)

## Get started

**With nothing to install:** [copy the instructions](INSTRUCTIONS.en.md) into Claude's settings.

**With the tools:** download this repository, open a terminal in its folder, then:

```bash
mkdir -p ~/.claude/skills
cp -r en/lean-token ~/.claude/skills/
python3 ~/.claude/skills/lean-token/scripts/verifie.py
```

The last line checks the tools on your machine in about a minute. Then, in Claude Code, just say "the tests take too long" or type `/lean-token`. You need Python 3.8 or later. Tested on Linux only. The scripts still print in French.

## The four skills

| Skill | When to use it | Status |
|---|---|---|
| [`lean-token`](en/lean-token/SKILL.md) | The AI spends too much, rereads or redoes work, or a version never gets finished. Any project, even one without code | used on our own project |
| [`lean-token-jeux`](en/lean-token-jeux/SKILL.md) | A game or 3D, mostly with Godot | used on one game |
| [`lean-token-web`](en/lean-token-web/SKILL.md) | A website or an application, C#/Angular or PHP | experimental |
| [`lean-token-qualite`](en/lean-token-qualite/SKILL.md) | A table of measurements or defects: Pareto, OEE, control chart, Cp/Cpk, gage R&R | experimental |

`lean-token` is the base. The others go next to it, with the same command: `cp -r en/lean-token-qualite ~/.claude/skills/`.

**What it looks like** on a small sample defect file (the causes, in order: scratch, burr, knock, dimension, missing part, other):

```text
$ python3 en/lean-token-qualite/scripts/pareto_trs.py pareto \
    en/lean-token-qualite/essais/exemples/pareto.csv --quantite nombre
Pareto sur 6 ligne(s), total 200, colonne « nombre »
* rayure                                  96   48.00 %   48.00 %
* bavure                                  54   27.00 %   75.00 %
* choc                                    30   15.00 %   90.00 %
  cote                                    12    6.00 %   96.00 %
  manque                                   6    3.00 %   99.00 %
  autre                                    2    1.00 %  100.00 %
80 % du total : 3 cause(s) sur 6 (marquées *).
```

The program calculates, the AI explains, the person decides.

## The method

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/methode-en-sombre.svg">
  <img src="images/methode-en-clair.svg" alt="Seven steps: queue, snapshot, tests before, change in a copy, tests after, enter as one block, done. A failure leads to a second attempt, then back to the queue" width="100%">
</picture>

1. **One open task.** Anything that changes the project is done one at a time. Anything that only reads it can run in parallel.
2. **Compare before and after.** Known failures are recorded, so a new one stands out.
3. **Two attempts, then roll back.** Never patch a patch.

**Tests run from fastest to slowest** and stop at the first failure: the code loads, the change works, whatever depends on it works, the essentials work, and everything else runs afterwards.

| Who | What for |
|---|---|
| The program | Count, compare, keep the queue, hold the lock, say yes or no |
| The AI | Understand, find the cause, write the fix and the program |
| The human | Direction, taste, priorities, risk, and the final "yes, that's good" |

To try the lock on its own, from inside a git repository: `python3 /path/to/lean-token/atelier/une-tache.py installe`.

## What we have not proven
- **The gain.** The first numbers above cover 16 hours of a partial count. They show a trend, not proof. We will add the next ones, good or bad.
- **Anywhere but here.** One main project, one team, no control group.
- **Quality on real data.** The calculations match published examples, but the skill has not been used on a shop floor yet.

The AI that wrote this page also took part in the work. [Our calculations, our mistakes and their corrections](STORY.md#how-much-can-be-saved)

## Try it, and tell us what breaks
Tell us what is wrong, unclear or useless: it helps more than a compliment. [Open an issue](https://github.com/Abrupt69/lean-dev-and-token/issues), without any confidential data. A small made-up file that shows the problem is enough.

## Read more
| Page | What is in it |
|---|---|
| [The story and the figures](STORY.md) | The week day by day, the five whys, DMAIC, the possible gain, other people's work |
| [Instructions to copy](INSTRUCTIONS.en.md) | The text to paste into Claude and Claude Code |
| [DMAIC for tokens](en/lean-token/references/dmaic.md) | The approach step by step, on any project |
| [Lean methods for an AI](en/lean-token/references/methodes.md) | Muri, Mura, Muda, 5 whys, PDCA, takt, 5S, SMED: which one for which problem |
| [Expert cheat sheets](en/lean-token/references/antiseches.md) | Evidence instead of memory: a small model went from 2 to 9 right answers out of 10 |
| [Mistakes already paid for](en/lean-token/references/deja-paye.md) | Eleven mistakes that cost us, and what to do instead |
| [Checking the check](en/lean-token-qualite/references/rex.md) | Eleven mistakes we made with tests and checks, and five questions before saying "proven" |
| [The tools](TOOLS.md) | Every script, our before / after test by test, limits, sources |
| [One night on the tests](EXPERIENCE.en.md) | What worked, what gave nothing, our mistakes |
| [The proof](PROOF.md) | What we checked and how |
| [Who does what](en/lean-token/references/qui-fait-quoi.md) | Handing a repeated task to a program |
| [The cost formula](en/lean-token/references/formule.md) | One session, one wait, the token yield as a single percentage. Our largest measured leak: 28% |
| [The seven cases](en/lean-token/references/cas.md) | Slow tests or startup: signs, actions, pitfalls |
| [Read less](en/lean-token/references/lire-moins.md) | Old outputs being reread, and what Lean AI, Caveman and Token Optimizer teach us |
| [Large projects](en/lean-token/references/gros-projets.md) | Small closed versions, cascading tests |

## Licence
[MIT](LICENSE).
