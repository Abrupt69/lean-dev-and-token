# Lean methods, translated for an AI

One method at a time, picked by the problem. The translations are ours; their effect is not measured yet unless stated.

| Problem | Method | Where |
|---|---|---|
| One big item to cut | DMAIC | [dmaic.md](dmaic.md) |
| A small improvement, quickly | PDCA | below |
| The same mistake comes back | 5 whys, then mistake-proofing | below |
| Yield drops, cause unknown | Muri, Mura, Muda | below |
| The budget melts too fast | Takt | below |
| Nobody knows when it will be done, or what it will cost | Estimate | below |
| Rules, files and tools pile up | 5S | below |
| Starting up is heavy | SMED | below |
| How much of what we pay is useful? | Token yield (OEE) | [formule.md](formule.md) |
| A precise fact to state | Cheat sheet and evidence | [antiseches.md](antiseches.md) |
| Too many things open | One open task at a time | [the skill](../SKILL.md), case 8 |

## Muri, Mura, Muda: where to look for the cause
Yield mostly shows Muda. Muri and Mura often produce it: look for them first.

| Loss | With an AI | First answer |
|---|---|---|
| **Muri**, overload | too much context, too many missions or agents at once | limit what is open |
| **Mura**, unevenness | bursts then waits, missions of very unequal size | cut into tasks of similar size |
| **Muda**, waste | context paid again, rework, duplicates | remove the cause, not the effect |

## 5 whys: as soon as a mistake comes back
- **When**: a mistake made twice, or a single one that cost a lot. Not for every detail.
- **Every answer rests on evidence**: log, test or measurement. An AI can invent five answers that sound right. Without evidence, write "assumed" and check.
- **Stop** at a cause you can act on, whether it is the third or the sixth. Never at a person, nor at "the AI got it wrong".
- **Read it backwards** with "therefore": the chain must hold both ways.

Measured example: 28% of the cost is paid again. Why? The cache expired. Why? The agent went more than 5 minutes without answering. Why? It was waiting for a test. Why the agent? Nothing else was watching the test. Cause: no rule forbade it.

## Mistake-proofing (poka-yoke): where the 5 whys end
First time: a written lesson. Second time: a program that prevents the mistake, or shows it at once. An instruction gets forgotten, a block does not. Check that it blocks, by making the mistake on purpose.

## PDCA: the small loop
Plan (the change and the expected result, written beforehand), do it once, check, keep or remove. It is the loop of every version ([rex.md](rex.md)). Unknown cause or big item: move to DMAIC.

## Takt: the budget per task
In a factory, takt = available time ÷ parts requested. Here:

**Takt = token budget left ÷ good tasks still to deliver**

Compare it with the real cost of a task that stayed good (`cout-par-tache.py`, same unit).
- **Cost below takt**: it fits.
- **Cost above takt**: the budget will not be enough. Drop tasks or raise the yield, before starting. Never lighten the checks.

Made-up example: 60 million left, 20 tasks, a takt of 3 million. At 4 million per task, only 15 will fit.

It is neither a speed nor a power: watts depend on tokens per second and on the energy of each one.

## Estimate (devis): before starting
Takt tells you what you can spend. The estimate tells you what the task will probably take, and the person decides **beforehand**.

**Coefficient = actual ÷ first guess** and **estimate = first guess × middle coefficient** (the median of similar tasks)

1. **Before**: the AI looks at the files involved, then writes its first guess, in minutes and tokens. It never touches it again. In a Git repository, `une-tache.py commence "name" --qui ME --idee 40` (from the [repository](https://github.com/Abrupt69/lean-dev-and-token/tree/main/atelier)) keeps the log by itself: times, guess, failed tests.
2. `devis.py LOG --duree 40` corrects it, and gives a range, the usual quality and the confidence.
3. **After**: note the actual time and how many times the check refused the work. Without the tool, one line per task is enough: `{"nom": "door", "debut": "2026-12-27 05:07", "fin": "2026-12-27 06:40", "idee": 60, "refus": 0}`. Tokens are read with `--transcriptions FOLDER`.
4. `devis.py LOG --bilan` compares announced with actual: delivered early, on time or late, by how much, and expected cost against actual cost. It also tells whether the corrected guess is off by less than the first one. For cost, note `--idee-tokens` when starting.

| The estimate | Where it comes from |
|---|---|
| **Time** | actual ÷ guess on finished tasks |
| **Cost** | the same in tokens, compared with takt |
| **Quality** | share of tasks right first time |

Real example, a single task: announced at 1 h, done in 1 h 32, coefficient 1.53. A similar task guessed at 40 minutes would therefore be announced at about 1 h.

**In money**: cost = millions of weighted tokens × price of one million tokens read by the model.
Re-reading, caching and writing already carry their weight, so a single price is enough (`--prix`). Example: 3 million with Claude Opus 5.6, at $4 per million read, is $12. Price noted on 27 December 2026 from the [official price list](https://platform.claude.com/docs/en/about-claude/pricing): check it again before announcing it. With a subscription, it is an equivalent, not the bill.

**This is the quality, cost, time triangle.** You cannot pull one side without moving the others: going faster by checking less is spending quality. Lean tries to improve all three by removing waste. So always announce them together.

**For a whole project**: add up the guesses on the **critical path**, the longest chain of tasks waiting for each other, and give that total to `--duree`. Count requests added along the way separately: they are often what pushes the end back. Do the sum again after each finished task, and show where things stand: done, in progress, left.
- **In parallel** only if the tasks are not linked, do not use the same machine and do not draw on the same budget. When in doubt, one after the other.
- **Just in time**: the right token, at the right moment, at the pace of takt. Do not prepare too early what will change, nor start what nobody is waiting for.
- **End time pushed back once**: bad luck. **Twice**: stop announcing and look for the cause.
- **Trap**: inflating the first guess to look accurate. The coefficient drops and the estimate is wrong again.
- **Why a log**: an AI on its own estimates badly. In one study (arXiv 2604.00010, 68 tasks), announced durations were 4 to 7 times the actual ones. In another (arXiv 2604.22750), agents that explore the project before predicting their tokens are the most accurate.
- **Already done by others**: [agent-estimate](https://pypi.org/project/agent-estimate/) (time and cost) and [tokencast](https://pypi.org/project/tokencast/) (cost) also learn from actual results. Here, the estimate adds quality and connects to yield, takt and SQDCEP. We have not compared them.
- **Not proven on our side yet**: that the gap shrinks over time. It takes about twenty recorded tasks.

## The project sheet: at the end
`devis.py LOG --projet --prix 4 --kwh 0.2` adds everything up: time, tokens, money, energy, quality.
- **Energy** = average **measured** watts × hours. The power printed on the power supply (600 W, for example) is a maximum, not what was used.
- **Online AI**: its energy is not given per task. Leave it empty rather than invent it.
- **Missing data**: the sheet says how many tasks each total covers. Never counted as zero.

**Then the loop closes**: the biggest loss on the sheet (time, tokens, refusals) becomes the next improvement to the method or to this skill. One at a time, with a proven cause, measured before and after on the next project. The person gives their approval. No gain: remove it.

## SQDCEP: the dashboard
Six families of indicators, as on the shop floor. One figure per line, read once per version. Not measured: say so, invent nothing.

| | The question | The indicator |
|---|---|---|
| **S**afety | Did the AI do anything risky without approval? | payments, publications, deletions without a yes: zero |
| **Q**uality | Right first time? | tasks without refusal or rework (`devis.py`) |
| **D**elivery | Done at the announced time? | tasks delivered on time, and by how much (`devis.py --bilan`) |
| **C**ost | How many tokens were useful? | yield, and cost per task that stayed good compared with takt |
| **E**nvironment | How much energy? | watt-hours per answer, only if they can be measured |
| **P**eople | Is the team the right size, and the person at ease? | number of agents at once; one question to the person, at each version |

Energy and tokens stay on two separate lines: one does not prove the other.

## High runners within reach
On the shop floor, the parts in highest demand are stored next to the workstation. Same here: count what is re-read or rerun most often, and put it closest (one-page sheet, script, saved answer). The rest goes further away, but is not thrown out. Check that the whole gains: on our side, one setting wrote twice as fast but read six times slower.

## 5S: between two versions
1. **Sort**: rules, tools and files no longer used. Propose the list, the person decides.
2. **Set in order**: one piece of information, one place.
3. **Shine**: copies, trials and folders left behind, only your own.
4. **Standardise**: same name, same place, same restart sheet.
5. **Sustain**: a new rule only comes in if an old one goes out, or if it proves its gain.

A rule that protects (test, backup, security) does not go just because it stopped nothing lately.

## SMED: start light
Take out of the start-up whatever can be ready beforehand: one-page sheet, useful lines already found, test already written. Load only the tools the task needs. Measure the starting baggage before and after.

## Real or false saving
**Real saving = tokens saved − tokens paid again later.** Judge it only once the task is finished and has stayed good.

## Left out, on purpose
- **A3**: DMAIC and the one-page sheet already do the job.
- **FMEA**: too heavy for everyday use. Bring it out if a failure can hurt someone, lose data or cost a lot.
- **Applying everything at once**: that would be Muri.
