---
name: lean-token
description: The lean method applied to working with an AI, on any project (software, website, data, documents, research). Fewer tokens and less time, without checking anything less. Load it when the AI spends too much, rereads or redoes, when a version never ends, when agents wait or get in each other's way, before launching several agents or a long test run, when a gain must be proven, or on hearing "it takes too long", "it eats tokens", "scrap", "waste", "lean", "DMAIC", "OEE", "yield", "estimate", "when will it be done". Fourteen measuring and testing scripts. Not for finding the cause of a failure.
---

# Lean Token: fewer tokens, less time, without checking anything less

This applies to any project run with an AI, even one without code.

**Data and facts.** No decision on an impression: a figure or a fact that was seen, its source, and its label, measured, calculated or assumed. A wrong figure is corrected out loud.

**Three kinds of work.** **Value added** changes the result. **Necessary non-value added** does not change it but prevents an error: checking, rereading, measuring. Keep it and make it lighter. **Waste** adds nothing: waiting, duplicates, rework. Remove it.

**The loop**: 1. measure; 2. choose the largest item, only one; 3. change one thing, in a copy; 4. prove: better than the spread between runs, and same result; 5. keep or undo, and say so; 6. start again or stop.

**Code first, reinforce afterwards.** Before a loop of tests or agents, write as a rule what is already known. Three rounds without progress: the rule is wrong, revise it.

## What we never sacrifice
- No test removed, emptied or made more tolerant to save time: same number of checks before and after. An outdated test is updated; it is removed only if what it checks no longer exists or is checked elsewhere, with the reason written down.
- Whoever fixes does not modify the test that judges them.
- A test is good only if it ran: code 0, **and** its end line, **and** no error displayed. It counts in steps, not in seconds.
- After speeding up a test, **put a fault back on purpose**: it must see it. Then remove it.
- The **full series** runs once per version. If long: the essentials and the affected tests decide on delivery, the rest follows behind, failures written down.

## Case 8. The AI keeps spending, but the result does not move forward
- **Sign**: agents relaunched on the same subject, a version that stays open, the same fix redone elsewhere, long rereading.
- **Before launching**: does this work need doing now? Already done elsewhere? Is a task open? Duplicate work, however well optimized, is still waste.
- **Do**: one open task at a time, one delivery per subject, one copy of the project. Alone by default. An agent wears blinkers: never a task larger than what it can see; tell it what is around, with the useful lines ([how](references/qui-fait-quoi.md)). Whatever can be counted goes through a script.
- **Between two unrelated tasks**: a new session, with a one-page sheet. Cutting without lightening saves next to nothing ([measurement](references/dmaic.md)). It never blocks: if it has waited 10 minutes for a click, withdraw the request and carry on here. Never two sessions on the same task.
- **An agent never waits more than 5 minutes.** Beyond that its cache expires and it pays for its whole context again. On our side: 36 to 44% of the cost of agents. It launches and it **ends**; a program waits, the main session reads the result. Do not wake the same agent after the wait: it would pay for everything again ([formule.md](references/formule.md)).
- **Cut long outputs at the entrance**: everything into a file, read only the verdict and the error lines. An output read once is reread at every later answer ([lire-moins.md](references/lire-moins.md)).
- **The token yield**, the OEE of an AI: Memory × Length × Quality, a single percentage. `memoire-perdue.py` gives M, `cout-par-tache.py` gives Q = 1 − scrap. **Before adding an agent, look at the yield of those running**: at 50%, raise the yield instead of buying a second machine ([formule.md](references/formule.md)).
- **Judge** by the cost per task that **stayed good**, rework and abandoned tasks included (`cout-par-tache.py`), never by the number of tokens alone. A check that avoids rework stays, even if it costs.
- **Pitfall**: squeezing too hard what the AI reads. In one study (arXiv 2607.12161), 38% fewer tool-output tokens gave a bill 6.8% higher. Wastes, causes and evidence: [qui-fait-quoi.md](references/qui-fait-quoi.md).
- **A mistake that comes back**: 5 whys, evidence for each answer, then a program that blocks it. Yield dropping: overload (Muri), unevenness (Mura), then waste (Muda). With the budget per task (takt), 5S and SMED: [methodes.md](references/methodes.md).
- **A fact to state** (option, version, price, limit): not from memory. Pull out the cheat sheet, quote the exact passage, have `antiseche.py` check the evidence. Nothing found: "I do not know" ([antiseches.md](references/antiseches.md)).
- **An estimate before starting**: time, tokens and quality, from tasks already finished, never by feel. The AI writes its first guess, `devis.py` corrects it, the person decides; at the end the actual figures are noted. No past: "I don't know yet" ([methodes.md](references/methodes.md)).
- **The full approach**, for any project: [dmaic.md](references/dmaic.md).

## With the person
- **Stop for a defect, never for a click.** Whatever needs their approval (paying, publishing, deleting) is set aside and reported; the rest of the work already authorized goes on.
- **A tool is missing**: ask once, when it is needed. What it is for, what it changes on the machine, what is lost by saying no. Without a clear yes, do without. Never install a local AI, never offer one unprompted, never leave a program running in the background.
- **The AI proposes, the person approves.** This skill does not change its own rules. Whatever is specific to the project goes into its `REX.md`, which no update overwrites.

## Time goes into tests or startup
Measure first: `python3 "${CLAUDE_SKILL_DIR}/scripts/ou-passe-le-temps.py" TRANSCRIPT_FOLDER --depuis 24`. The leads it prints carry these numbers. Then read **a single** case in [cas.md](references/cas.md), with its examples and pitfalls.

| Case | Sign | Do |
|---|---|---|
| 1 | Startup is longer than the test | Prepare once what does not change; one startup for several tests |
| 2 | Same test relaunched, nothing useful changed | `deja-bon.py` |
| 3 | Everything is loaded to test one thing | The thing alone first, the whole at the end, always |
| 4 | The queue is long, the machine is free | `plusieurs.py`, `file-places.py`, one folder per test |
| 5 | Waiting without doing anything | Launch behind, prepare what follows, wait for a real end |
| 6 | The full series after every edit | Cascade: loads, works, neighbours, essentials, rest; closed version |
| 7 | Exploring what the data already says | One mark per rule, simulate a sample |

**Prove**: `avant-apres.py`, at least three runs on each side, alternating, same result. A different result: gain refused, however large. Detail and report table: [cas.md](references/cas.md).

## When to stop
- The item you targeted no longer dominates. An item that takes 10% of the time will never give back more than 10%.
- The time left to gain (gain × planned launches) is smaller than the time it would take.
- Two attempts on the same item without a proven gain: say so and move on.
- No item dominates: go back to the real work. Set how long the optimization may last **before** starting.
- Three improvements in a row without a visible effect: ceiling reached. Keep watch, and look elsewhere.
- A small project of a few days: the method may cost more than it returns ([B/C](references/dmaic.md)).

## Improving at every version
**First use on a project already under way**: offer the starting review. Measure, see what the machine can already do on the spot, look for what keeps coming back, write five proven lessons, thirty minutes at most ([rex.md](references/rex.md)).

One `REX.md` file per project: read before a version, completed with five lines after. **A single improvement per version**, the one for the largest measured item, measured again at the next, then kept or removed. Whoever is judged does not choose the judge. Detail: [rex.md](references/rex.md). Before a large piece of work, read [the mistakes already paid for](references/deja-paye.md).

## The fourteen scripts
Python 3.8 or later, no dependencies, tried on Linux only. `--help` gives the options, [outils.md](references/outils.md) the exit codes and limits. The command comes after `--`.

| Question | Script |
|---|---|
| Where does the time go? | `ou-passe-le-temps.py` |
| How long, how many tokens, and what quality to expect? | `devis.py` |
| Where do the tokens go? | `ou-partent-les-tokens.py` |
| What do waiting agents cost? | `memoire-perdue.py` |
| How much of old outputs is reread? | `vieilles-sorties.py` |
| What does a task that stayed good cost, and how much scrap? | `cout-par-tache.py` |
| What was written, then overwritten? | `ce-qui-reste.py` |
| Does this evidence exist in the card? | `antiseche.py` |
| Has this test already passed? | `deja-bon.py` |
| How do we share the machine? | `file-places.py` |
| How many tests can this machine take? How to start one without saturating it? | `poids.py` |
| How do we run several tests? | `plusieurs.py` |
| Is it really faster? | `avant-apres.py` |
| Do the tools work here? | `verifie.py` |

## Sheets to read only if needed
- **The cost formula**, the right session length, the price of a wait: [formule.md](references/formule.md).
- **Video game, Godot, 3D**: the `lean-token-jeux` supplement, a separate skill, to install only if needed.
- **Website, application, C#, Angular, PHP**: the `lean-token-web` supplement, on trial. It runs only the tests affected.
- **Large project**, a version that never ends, a series over 30 minutes: [gros-projets.md](references/gros-projets.md). Small closed versions, cascading tests, sorting failures.
- **Too many tokens**, the AI launches, waits and rereads: [qui-fait-quoi.md](references/qui-fait-quoi.md). The machine repeats, the AI thinks, the human decides.
- **Computing** passages, holds, cover: [marquer.md](references/marquer.md).

By Dorian Boyer, MIT licence.
