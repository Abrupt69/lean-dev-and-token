# Lean methods, translated for an AI

One method at a time, picked by the problem. The translations are ours; their effect is not measured yet unless stated.

| Problem | Method | Where |
|---|---|---|
| One big item to cut | DMAIC | [dmaic.md](dmaic.md) |
| A small improvement, quickly | PDCA | below |
| The same mistake comes back | 5 whys, then mistake-proofing | below |
| Yield drops, cause unknown | Muri, Mura, Muda | below |
| The budget melts too fast | Takt | below |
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
