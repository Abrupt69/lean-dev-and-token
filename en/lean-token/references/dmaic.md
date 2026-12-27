# DMAIC: cutting wasted tokens, on any project

DMAIC is the lean six sigma approach: define, measure, analyse, improve, control. Go all the way round on **one** waste, then start again.

| Step | The question | What you do | Move on when |
|---|---|---|---|
| **D**efine | What costs without moving forward? | One sentence, one target figure, one date. Say what must not drop: quality, tests. | The sentence still works without the word "AI". |
| **M**easure | Where do the tokens go? | The three counters below, before touching anything. | You have a dated "before". |
| **A**nalyse | Why? | [Five whys](methodes.md) on the biggest item, evidence for each. End at a missing or unenforced rule, not at a person. | The cause explains the figure, and you know what would prove it wrong. |
| **I**mprove | What is the smallest change? | **One** change, preferably a program that says yes or no. | At least five tasks of similar size were done with it. |
| **C**ontrol | Does it hold? | Same counters, same settings. It helps: lock it in. It does not: remove it and write that down. | The saving holds on the next version. |

## Measure: three counters
```bash
cd ~/.claude/projects
python3 SCRIPTS/ou-partent-les-tokens.py ./PROJECT-NAME --jours 7
python3 SCRIPTS/ce-qui-reste.py /path/to/project --jours 30
python3 SCRIPTS/cout-par-tache.py --help
```
`SCRIPTS` is the skill's `scripts/` folder. Type `./` before the name: these folders often start with a dash, which would be read as an option. `--jours` means days.

| Counter | Tells you | Does not tell you |
|---|---|---|
| `ou-partent-les-tokens.py` (where the tokens go) | reread or written, agents or main session, day by day | whether it was useful |
| `ce-qui-reste.py` (what is left) | lines written, still there or overwritten: the scrap | what was redone before being committed |
| `cout-par-tache.py` (cost per task) | cost of a task that stayed good, rework included, and scrap rate | anything, without a task log |

## Analyse: from the figure to a lead
| You see | Lead | First change to try |
|---|---|---|
| Almost everything is reread, little is written | sessions too long, project reread every time | one session per task, restarting from a **short sheet** (see below) |
| Agents make up most of the cost | work cut too thin, each one rediscovers | solo by default, fewer agents, better briefed |
| The cost of one agent climbs day after day | missions that keep growing | one mission, one question, one limit |
| Many lines overwritten in the same place | vague request, two copies, taste not settled | decide on a mock-up before building |
| Tasks redone | a test that does not see the fault | write the test first, roll back after two failures |

A lead is not a cause: check it on two or three real tasks.

## Three kinds of tokens
- **Useful**: it changes the result.
- **Necessary**: it changes nothing, but it protects. A test, a backup, a read-through before delivery. Make it cheaper, do not remove it.
- **Wasted**: it changes neither the decision, nor the quality, nor what you keep for later.

Overwritten work is not always wasted. If it taught something that was then used, it belongs. If it was redone because the request was vague or the test was blind, it is scrap.

## The scrap rate
**Scrap rate = cost of abandoned tasks and rework ÷ cost of all tasks.** `cout-par-tache.py` gives it, along with the share of tasks right first time.

| Stage | Target |
|---|---|
| Start | measure, do not judge |
| Then | 10% at most |
| Then | 5% at most |
| Cruising | 2% at most |

These stages are a choice, not a standard. Move to the next one when the stage holds over the last twenty tasks: with fewer, a single miss moves everything.
- **This is scrap**: a fault delivered then repaired, work redone because the request was misunderstood, a test that saw nothing, duplicated work.
- **This is not**: the person changes their mind after seeing it, a mock-up made in order to choose, a trial meant to teach. That is a new task.
- **Every scrap has its cause written down** in one line, and becomes one more test or rule.
- **Pitfall**: a target makes people hide rework, or stop trying anything. Whoever did the work does not decide alone that it was not rework.
- Not to be confused with reread context: that is another item, reduced in other ways (light restarts, fewer agents, fewer round trips).

## Five indicators, no more
| Indicator | Question | Where it comes from | Wanted direction |
|---|---|---|---|
| Cost per task that stayed good | What does a real result cost? | `cout-par-tache.py` | down |
| Scrap rate | How much to redo or throw away? | `cout-par-tache.py` | down |
| Right first time | How many pass without rework? | `cout-par-tache.py` | up |
| Reread context | How much to pick the file back up? | `ou-partent-les-tokens.py` | down, without aiming for zero |
| Blocking faults after delivery | Do we break things? | counted by hand, at every version | zero |

Read them **together**, once per version. A cost that drops while faults rise is not a saving. Note the **number of finished tasks** alongside: fewer open tasks shorten lead times, but can lower throughput.

## Before launching, every time
1. Does this need doing now?
2. Has it already been done elsewhere?
3. Is another task open?
4. How will we know it is good?

One answer missing: do not launch.

## What we saw on five projects
Measured on 27 December 2026 on the transcripts still kept. Same person, different periods and sizes. Computed with the former price ratios (cache write 1.25, reread 0.1), not redone since.

| Project | Active days | Context loaded or reread | Due to agents | Lines overwritten |
|---|---|---|---|---|
| A | 29 | 92% | 82% | 7% |
| B | 20 | 96% | 89% | 22% |
| C | 9 | 86% | 71% | 4% |
| D | 9 | 81% | 38% | not measured |
| E | 8 | 84% | 64% | 3% |

- **Everywhere, most of it goes to loading and rereading**, not to writing. So it is not specific to one project.
- **Overwritten code is a minority.** Cutting scrap helps, but it is not the biggest item here.
- Lines counted over 120 days for A, B and C. For E, only two days of history: its 3% is provisional.
- Reread context is not all waste: an AI has to read in order to understand. Reading the same unchanged file twice costs next to nothing here (reads through shell commands not seen).

## Proving: the measurement, recurrence, B/C
In this order. A wrong measurement makes all the rest wrong.
1. **Validate the measurement (R&R)**: same transcripts, same price list, two calculations, then another person or another machine. Tokens must match exactly. "Stayed good or redone" is a judgement: make it twice, without seeing the first answer. Seen on our side: the same version was worth 2.45 M, then 1.79 M, because the price list had changed.
2. **Write beforehand what would prove you wrong**, with the thresholds.
3. **Recurrence rate** = lessons whose defect came back ÷ lessons put to the test. It says whether you are learning. If it does not fall, the rules are written but not followed: a program is needed.
4. **B/C**, benefit over cost = tokens saved ÷ tokens spent by the method (reading, sheets, checks, measurements, rework it causes). Above 1: paid back. Give it with the net gain and the size of the project.
5. **With and without**, on the same tasks, twenty or so at least, compared in pairs (Wilcoxon). Without this control, you describe, you do not conclude. A box plot shows what the average hides: the few tasks that blow up. An R² says two things move together, not that one causes the other.

**Not measured yet on our side**: B/C, recurrence, and the trial with and without.

## The light restart
Measured on 27/12/2026 over one week and two machines: after an automatic summary, a session restarts with about 125,000 tokens. Cutting a session at 200,000 then saves only 2%, by computation. With a restart at 60,000, it would be 15%. **What matters is the weight of the restart, not the cut itself.**
- **When**: between two unrelated tasks. Not in the middle of a task.
- **How**: a new session, with a one-page sheet. Goal, decisions made, useful files and lines, what is proven, what is left to do. Nothing of the history.
- **Pitfall**: a forgotten decision costs a redo. The person rereads the sheet, or the new session restates the goal and the prohibitions before starting.
- **Not proven yet on our side**: the real effect, at equal quality, is measured by the cost per task.

## What studies say
| Study | Result | What we do with it | Caution |
|---|---|---|---|
| Vartziotis et al., arXiv 2611.20873 | 94.8% of tokens are rereads; a fresh session per task would lower the estimated energy by about 60% | light restart | a single engineer, modelled energy |
| Sjøberg, ESEM 2018 | more than 8,000 work items, five teams: less work in progress goes with shorter lead times, but lower productivity | also count finished tasks; keep in parallel what does not interfere | a single company, humans, abstract read |
| Weinberger and Hozez, arXiv 2607.12161 | 38% fewer tool tokens, a bill 6.8% higher | judge by the cost per successful task | abstract read |
| Guégain et al., 2026 | a model on a phone is on average three times less efficient than on a server | move **simple computations** to the local machine, not the model to save energy | phones, abstract read |
