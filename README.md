<h1 align="center">Lean Dev and Token</h1>

<p align="center"><b>The lean method, applied to building software with AI.</b><br>
The whole journey, from the first problem to the final number.<br>
Free skills for <a href="https://code.claude.com/docs">Claude Code</a>, in English and French.<br>
By <b>Dorian Boyer</b>, continuous improvement engineer.</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/banniere-en-sombre.svg">
  <img src="images/banniere-en-clair.svg" alt="A tangled line becomes a straight line with seven steps: queue, snapshot, before, change, after, enter, done" width="100%">
</picture>

<p align="center"><a href="#get-started">Get started</a> · <a href="#the-journey">The journey</a> · <a href="#where-it-leads-the-oee-of-a-token">OEE</a> · <a href="#where-this-could-go">What's next</a> · <a href="#the-four-skills">The skills</a> · <a href="SUMMARY.md">In one page</a> · <a href="LISEZMOI.md">Français</a></p>

Building with AI is very fast, at first. Then too many things are open at once, you wait, you redo work, and every step costs more. A continuous improvement engineer recognized a factory-floor problem, and applied factory-floor methods to it.

## Get started

**With nothing to install:** [copy the instructions](INSTRUCTIONS.en.md) into Claude's settings.

**With the tools:** download this repository, open a terminal in its folder, then:

```bash
mkdir -p ~/.claude/skills
cp -r en/lean-token ~/.claude/skills/
python3 ~/.claude/skills/lean-token/scripts/verifie.py
```

The last line checks the tools on your machine in about a minute. Then, in Claude Code, just say "the tests take too long" or type `/lean-token`. You need Python 3.8 or later. Tested on Linux only. The scripts still print in French.

## The journey

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/dmaic-en-sombre.svg">
  <img src="images/dmaic-en-clair.svg" alt="DMAIC in five steps: define, measure, analyze, improve, control" width="100%">
</picture>

### D. Define: everything is going in all directions

After a few days, every step cost more than the last, and one version never got finished.

> "Let's stop everything and take stock. It's going in all directions, isn't it?"

### M. Measure: where does the money really go?

One week of work, counted:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/chiffres-en-sombre.svg">
  <img src="images/chiffres-en-clair.svg" alt="82% of the cost is context loaded or reread; an agent costs 4.3 times more after five days; 28% of the cost is paid twice, because of waiting" width="100%">
</picture>

The AI spends most of its budget reading, not writing. And when an agent waits more than five minutes, its cache expires: it reads everything again, and you pay for everything again.

### A. Analyze: find the cause, not the culprit

| | In a factory | With an AI |
|---|---|---|
| **Muda** | waste | rereading, waiting, redoing |
| **Muri** | overload | too many agents, too many open topics |
| **Mura** | unevenness | launching everything at once, then waiting |

Five whys later, the cause was not the model. **Nothing stopped us from starting something new before finishing what was open.** [The five whys](STORY.md)

And one trap: **a token saved is not always a token well used.** Skip a useful check, and you may have to redo the work and pay again.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/trois-en-sombre.svg">
  <img src="images/trois-en-clair.svg" alt="A well-used token moves the work forward. A truly saved token is never missed. A false saving comes back to be paid for." width="100%">
</picture>

### I. Improve: one task starts, one task ends

This is one-piece flow. And because people forget rules, a program enforces this one, like a mistake-proofing device (poka-yoke): with no open task, the commit is refused.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/methode-en-sombre.svg">
  <img src="images/methode-en-clair.svg" alt="Seven steps: queue, snapshot, tests before, change in a copy, tests after, enter as one block, done. A failure leads to a second attempt, then back to the queue" width="100%">
</picture>

1. **One open task.** Anything that changes the project is done one at a time. Anything that only reads it can run in parallel.
2. **Compare before and after.** Known failures are recorded, so a new one stands out.
3. **Two attempts, then roll back.** Never patch a patch.

To try the lock on its own, from inside a git repository: `python3 /path/to/lean-dev-and-token/atelier/une-tache.py installe`.

We also prepare once what never changes (SMED), and load only what is needed:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/resultats-en-sombre.svg">
  <img src="images/resultats-en-clair.svg" alt="Durations before and after, on four tasks" width="100%">
</picture>

### C. Control: faster, but still as good?

We replayed 12 everyday tests on the old and new versions: same answers, apart from compute times and added checks. Then we introduced seven faults on purpose to see whether the tests would catch them. Two slipped through, and we fixed the checks. [The evidence](PROOF.md)

## Where it leads: the OEE of a token

In a factory, OEE (overall equipment effectiveness) is the share of planned time a machine spends making good parts. Adapted to AI: out of 100 tokens paid for, how many did real work?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/cent-en-sombre.svg">
  <img src="images/cent-en-clair.svg" alt="Out of 100 tokens paid for: before, at best 73 did real work; since, at best 97" width="100%">
</picture>

| **Yield = M × L × Q** | The question | Before, 7 days | Since, first 16 hours |
|---|---|---|---|
| **M**, memory | Was context paid for again after a wait? | 75% | 99% |
| **L**, length | Are sessions the right length? (estimated) | 97% | 97% |
| **Q**, quality | Did the work hold up? | not measured | not measured |
| **M × L** | The yield, without quality | **73%** | **97%** |

**97% is a ceiling, not our OEE yet**: if 10% of the work had to be redone, it would drop to 87%. M rose mostly because we launch far fewer agents. Comparing like with like, the token saving is about 3%; the high estimate is 24%. [How it is calculated](en/lean-token/references/formule.md)

It reads the same way as on the shop floor: before buying a second machine, check how well the first one is running. The same goes for adding an agent.

## Where this could go

This is very new, and we do not know yet how the skill will be used elsewhere. These are ideas, not promises:

1. **Measure quality**, by counting the tasks that had to be redone, to get a complete OEE.
2. **Try it on other projects**: a website, an application, documents. Do the same leaks show up?
3. **Track a team's OEE**: several people, several agents, one number, and an alert when it drops.
4. **Go the other way**: bring AI back to the shop floor with [`lean-token-qualite`](en/lean-token-qualite/SKILL.md) (Pareto, OEE, control charts), still experimental.

Trying it on another project? [Tell us how it went](https://github.com/Abrupt69/lean-dev-and-token/issues), especially if it did nothing. No confidential data, please: a small made-up file is enough.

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

## What we have not proven
- **The gain.** The first numbers above cover 16 hours of a partial count. They show a trend, not proof. We will add the next ones, good or bad.
- **Anywhere but here.** One main project, one team, no control group.
- **Quality on real data.** The calculations match published examples, but the skill has not been used on a shop floor yet.

The AI that wrote this page also took part in the work. [Our calculations, our mistakes and their corrections](STORY.md#how-much-can-be-saved)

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

## What the skill does
- **At the start**: it looks at the project and the machine, measures, and draws lessons from what is already there. It asks before installing anything.
- **Before each task**, once a few are behind it: an estimate, with time, cost and usual quality.
- **During**: one task at a time, and a stop before the machine is saturated.
- **After**: lessons learned, then a single improvement, measured.
- **At the end**: the project sheet and the SQDCEP dashboard (safety, quality, delivery, cost, environment, people).

Not proven yet: that estimates get more accurate over time. It takes about twenty recorded tasks.

## Licence
[MIT](LICENSE), © 2026 Dorian Boyer.
