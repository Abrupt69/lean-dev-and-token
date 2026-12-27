---
name: lean-token
description: Moves a project forward faster and with fewer tokens, without checking anything less. Load it when tests or startup are too slow, when tests are rerun for nothing, when agents wait or get in each other's way, when the AI spends too much, rereads or redoes, when a version never ends, before starting a long test series, a long computation or several agents, when a gain must be proven, or when you hear "it takes too long", "it burns tokens", "scrap rate", "waste", "lean", "DMAIC", "optimize the tests". Works for any language. Has scripts: where the time goes, where the tokens go, cost per task, overwritten code, test already passed, queue, parallel tests, before / after. Sheets for Godot (startup, stuttering frames, crowds, physics, headless tests), modelling from coarse to detailed, passages and cover computed instead of explored. Not for tracking down the cause of a bug.
---

# Develop faster, without checking anything less

The loop, in this order:
1. **Measure** where the time goes. No fix before that.
2. **Choose** a single case below: the one for the biggest item.
3. **Change one thing only**, in a copy or a branch.
4. **Prove it**: faster by more than the spread between runs, and same result.
5. **Keep or undo.** No proven gain: undo it and say so.
6. **Measure again**, or stop (see "When to stop").

**Is the problem token spending, not waiting?** Go straight to case 8: same loop, other counters.

**Code first, reinforce afterwards.** Before starting a loop of tests, training or agents, write as a rule what is already known. The loop only fixes the rest, with a number of rounds set beforehand. Three rounds without progress: the rule is wrong, revise it (case 7).

## What we never give up
- No test removed, emptied or made more tolerant to save time. Count the checks before and after: same number.
- Whoever writes the fix does not edit the test that judges it. If the test is wrong, say so and fix it separately.
- A test only passes if it really ran: code 0, **and** its end line ("FINI", meaning "done") present, **and** no error displayed.
- After speeding up a test, **put a fault back on purpose**: the test must catch it. Then remove the fault.
- A test counts in steps, not in seconds. "While less than 15 s" checks less on a busy machine, and still says "passed". The time limit is a safety net: reaching it is a failure.
- **Tidy up at each version**: an outdated test is updated; it is removed only if what it checks no longer exists or is already checked elsewhere, with the reason written down. Slow or flaky does not mean outdated.
- The **full series** runs once per version, skipping nothing. If it is long, the essentials and the affected tests go first and decide the delivery; the rest follows behind, and its failures are written down, never hidden (see case 6).

## 1. Measure where the time goes
The scripts are in `${CLAUDE_SKILL_DIR}/scripts/` (if that name shows up as is: the `scripts/` folder next to this file). They print their messages in French. Example, with `DOSSIER_DE_TRANSCRIPTIONS` = transcript folder and `nom-du-lanceur` = name of your test launcher:
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/ou-passe-le-temps.py" DOSSIER_DE_TRANSCRIPTIONS --depuis 24 --essais "nom-du-lanceur"
```
- Claude Code transcripts are `.jsonl` files, usually under `~/.claude/projects/`. Take the project's folder, not everything.
- Without transcripts: run each command through `ou-passe-le-temps.py --note temps.tsv -- COMMANDE` (your command), then read `temps.tsv` with the same script. It flags « dort ou attend » (sleeping or waiting): at least 5 s, with less than a quarter of it spent computing. Then look for the hidden sleep, the fixed delay, the network or the lock. On Godot without a window: [hidden sleep](references/godot-essais.md).
- This flag is not proof: computing done by a detached program, a server, a container or another machine is not seen, and an overloaded machine misleads it. If there is a queue, put `--note` **after** it: `file-places.py -- python3 …/ou-passe-le-temps.py --note temps.tsv -- COMMANDE`.
- Sorting is done by keywords. Look at the list of the longest commands, then correct with `--essais` and `--regle "nom=expression"` (name=expression).
- The « pistes » (leads) it prints carry the numbers of the cases below.
- For **one** slow command: `time COMMANDE`. If "user + sys" is far below "real", it is sleeping or waiting: find out on what before optimizing a computation.

For reference: across 55 agents on a game project, about 75% of the time went to waiting for a test, the queue or a computation, and 18% to thinking and writing (measured by us on 24/12/2026 on their transcripts; hardware not recorded; sorted by keywords, so approximate). This is not a rule: measure your own.

## 2. Choose from the measurement

### Case 1. Startup takes too long
- **Sign**: the useful part of the test is short, the startup or the build is long.
- **Do**: time the startup step by step and only deal with the longest step. Prepare once what does not change, and keep it on disk with the fingerprint of its source. Keep the build caches. Make one startup serve several tests.
- **Game**: one opening of the level plays six tests, with a reset between each.
- **Application**: a test database prepared once, then copied or rolled back by transaction for each test.
- **Pitfall**: one test pollutes the next. Proof needed: play the same test at the start and at the end of the series, then alone; all three results are identical. At the slightest doubt, the test run alone is the one to trust. A program kept open is replaced as soon as the code changes, at the first error, or if it slows down.

### Case 2. Tests are rerun for nothing
- **Sign**: same command run again, no relevant file changed.
- **Do**: run the test through `deja-bon.py`. It only reruns if a tracked file, the command or the program has changed.
- **Game**: a sound was changed; the collision test does not run again.
- **Application**: a help page was changed; the payment test does not run again.
- **Pitfall**: a forgotten dependency gives a false « déjà bon » (already passed). Without `--dep`, the whole git repository is tracked: that is the safe choice, but the smallest changed file triggers a rerun. The two examples above need `--dep`. With it, change on purpose a file the test depends on: the test must run again. A command that contains a fresh folder at each launch is never « déjà bon », and nothing warns you: set that variable **before** `deja-bon.py`, not after `--`. Never for a speed measurement, nor for a test that passes only half the time.

### Case 3. Everything is loaded to test one thing
- **Sign**: most of what is loaded is not looked at by the test.
- **Do**: three levels. First, what can be checked without opening the program (data, syntax, types). Then the thing alone, in an empty scene, without display if a measurement is enough. The whole at the end.
- **Game**: a movement is tested on an empty floor, a street in its own piece of the city.
- **Application**: a calculation rule is tested without server or browser; a screen, with fake data.
- **Pitfall**: right on its own, wrong in the whole (nearby wall, other bodies, real data). One run in the real place is still required before delivering.

### Case 4. Only one test at a time
- **Sign**: the queue is long while cores and memory are free.
- **Do**: `plusieurs.py` for a list of tests, `file-places.py` when several agents share the machine. Give each test its own folder, port and database. The longest ones start first. A series never ends before its longest test: that is the one to split into parts. Together, in this order: `plusieurs.py`, then `deja-bon.py`, then `file-places.py`, then the test. That way, a test that has already passed takes no slot.
- **Game**: one save folder per running game (`ESSAI_DOSSIER`).
- **Application**: one port and one database per test, chosen with `ESSAI_PLACE`.
- **Pitfall**: two tests that write to the same place corrupt each other's results. A test that fails only in parallel has a cause: look for it, do not rerun until it says "passed". A speed measurement always runs alone (`--seul`). The time limit goes inside the queue (`--duree`), never around it: the wait would eat into the test's time.

### Case 5. Waiting and doing nothing
- **Sign**: `sleep` commands, or an agent stopped in front of a test.
- **Do**: run in the background and prepare what comes next: write the next test, review, check what can be checked without running anything. Group several questions into a single launch. Wait for a real end (end of task, process ID), not for a random duration. A long computation is split into independent parts and resumes where it stopped.
- **Game**: while a level is being built, write the test that will check it.
- **Application**: during the build, review the code diff and prepare the report.
- **Pitfall**: changing, during the test, a file that it reads; its result no longer proves anything. Work on something else or in a copy. Always come back to read the exit code and the end line. A script that waits with `pgrep -f` can find itself.

### Case 6. The full series after every small edit
- **Sign**: one line changed, everything is rerun.
- **Do**: the shortest test that shows the fault, then the neighbours affected, then the full series **only once**, just before delivering. While you are still working on it, `plusieurs.py --stop` stops at the first failure.
- **Game**: a stair step changed: that staircase, then the whole route, then the series.
- **Application**: a tax calculation changed: its test, then cart and invoice, then the series.
- **Long series**: cut it in two. First the essentials (start, save and resume, the basic actions) plus the tests this version touches: a few minutes. The rest runs behind, launched by a script, with no agent waiting. A failure blocks if it stops people using the program or damages data; the others go to the next version.
- **A cascade, not brute force**: 1. the program parses without errors; 2. what we just did works; 3. what is linked to it still works (look for who uses the changed files); 4. the essentials; 5. the rest, behind. Stop at the first level that fails, and resume there. A failure found only at level 5 reveals a forgotten link: add it to level 3.
- **Closed version**: once its tests start, nothing new gets in. Anything new goes to the next one, otherwise everything is replayed at each addition.
- **Pitfall**: forgetting a neighbour. Find it by looking at who uses the changed file, not from memory. The stop happens **between** two levels: within a level, run to the end to get every failure at once. So `--stop` is only for while you are still working on it.

### Case 7. Exploring to discover what the data already says
- **Sign**: a long computation tries thousands of cases (passages, drops, holds, combinations) although the shape or the rule is known.
- **Do**: read the data once into a grid, set one **mark** per rule, simulate only a sample to check. Mark, do not erase.
- **Game**: where to walk, fall, hold on, take cover. All the roofs of a district: 143 s, instead of about 2 h 14 (extrapolated).
- **Application**: each person's rights read from the roles table, then a few accounts tried.
- **Pitfall**: a wrong rule is wrong everywhere at once. Compare with a part already explored, put faults back, walk a real body. Method and evidence: [marquer.md](references/marquer.md).

### Case 8. The AI spends, the result does not move
- **Sign**: agents relaunched on the same subject, a version that stays open, the same fix redone elsewhere, long rereading.
- **Before launching**: does this work need doing now? Already done elsewhere? Is a task open? Duplicate work, however well optimized, is still waste.
- **Do**: one open task at a time, one delivery per subject, one copy of the project. Alone by default. An agent wears blinkers: never a task larger than what it can see; tell it what is around, with the useful lines ([how](references/qui-fait-quoi.md)). Whatever can be counted goes through a script.
- **Between two unrelated tasks**: a new session, with a one-page sheet. Cutting without lightening saves next to nothing ([measurement](references/dmaic.md)).
- **Judge** by the cost per task that **stayed good**, rework and abandoned tasks included (`cout-par-tache.py`), never by the number of tokens alone. A check that avoids rework stays, even if it costs.
- **Pitfall**: squeezing too hard what the AI reads. In one study (arXiv 2607.12161), 38% fewer tool-output tokens gave a bill 6.8% higher. Wastes, causes and evidence: [qui-fait-quoi.md](references/qui-fait-quoi.md).
- **The full approach**, for any project (define, measure, analyse, improve, control): [dmaic.md](references/dmaic.md).

## 3. Prove the gain
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/avant-apres.py" --avant "COMMANDE" --apres "COMMANDE" --sortie-identique --lancements 200 --minutes 30
```
- At least three runs on each side for a first opinion, five to conclude, alternating, same machine, nothing else running. If there is a queue, it goes **around** `avant-apres.py`, never inside `--avant` (before) or `--apres` (after): the wait would be counted. Three "before" then three "after" also measure the machine's mood. Google Benchmark documents 40% less spread on average when runs are randomly interleaved (`docs/random_interleaving.md`); our script alternates, and its effect has not been measured.
- A gain smaller than the spread between runs is noise. A different result: gain refused, even a huge one.
- `--sortie-identique` (identical output) compares all the text: a duration, a date or a path in the output is enough to make it fail. Filter with `| grep` to keep only the check lines.
- Smoothness or response time is judged on the median, the slowest 1% and the worst case. An average hides stutters.
- The numbers for `--lancements` and `--minutes` are your own: launches still planned, minutes spent optimizing.

Speeding up the program itself follows the same loop: the language's profiler points to the function, you fix only the most expensive one, you measure again without the profiler. To see a slowdown coming: a small fixed run, same machine, result dated and compared with the previous one.

## 4. When to stop
- The item you targeted no longer dominates. An item that takes 10% of the time will never give back more than 10%.
- The time left to gain (gain × planned launches) is smaller than the time it would take.
- Two attempts on the same item without a proven gain: say so and move on.
- No item dominates: go back to the real work. Set how long the optimization may last **before** starting.

## 5. Improve at each version (lessons learned)
What cost time, why, and what we change. One file per project, `REX.md`, next to the shared instructions (never in this skill: it holds the project's details).
1. **Before a version**: read the rules at the top of the file and its last three entries.
2. **After each version**, or as soon as more than 15 minutes went for nothing: an entry of five lines at most. What happened, the cost (measured, or "not measured"), the cause, what we change, and how we will see it works.
3. **One improvement per version**: the biggest measured item, proven as in point 3. The others wait in a list.
4. **At the next version**, measure again. Proven gain: keep. No gain: remove, and write it down.
5. **The same cause comes back twice**: the written rule was not enough. Turn it into a check in a script.
6. **Whoever is judged does not choose the judge**: the indicator, the tests and the threshold are set beforehand, and the AI does not change them to succeed.
7. A lesson that holds for any project moves up into this skill, in one line, replacing a less useful one. The skill must not grow.
- **Pitfall**: spending more time improving than delivering. An entry takes five minutes, and it never delays a version that is ready.

## 6. Report, even when disappointing
| What | Before (median, spread) | After (median, spread) | Runs | Same result? | Kept? |
|---|---|---|---|---|---|

Add: machine and date; number of checks before and after; fault put back on purpose, caught or not; what was undone and why; what was not tried. Each number says whether it is **measured**, **documented** (source) or **reported** (source). A zero gain is written "no gain".

## The nine scripts
Python 3.8 or later, no dependencies, tried on Linux only. `--help` gives the options, [outils.md](references/outils.md) the exit codes and limits. The command comes after `--`.

| Question | Script |
|---|---|
| Where does the time go? | `ou-passe-le-temps.py` |
| Where do the tokens go? | `ou-partent-les-tokens.py` |
| What does a task that stayed good cost, and how much scrap? | `cout-par-tache.py` |
| What was written, then overwritten? | `ce-qui-reste.py` |
| Has this test already passed? | `deja-bon.py` |
| How do we share the machine? | `file-places.py` |
| How do we run several tests? | `plusieurs.py` |
| Is it really faster? | `avant-apres.py` |
| Do the tools work here? | `verifie.py` |

## Sheets to read only if needed
- **Godot** project (it has a `project.godot`): read the sheet for your problem, not all four. [Startup](references/godot-ouverture.md), [graphics](references/godot-graphismes.md), [crowds and physics](references/godot-foule-physique.md), [tests](references/godot-essais.md).
- **Large project**, a version that never ends, a series over 30 minutes: [gros-projets.md](references/gros-projets.md). Small closed versions, cascading tests, sorting failures.
- **Too many tokens**, the AI launches, waits and rereads: [qui-fait-quoi.md](references/qui-fait-quoi.md). The machine repeats, the AI thinks, the human decides.
- **Building** a building, an object, a weapon or a vehicle: [modeliser.md](references/modeliser.md).
- **Computing** passages, holds, cover: [marquer.md](references/marquer.md).
- **Tuning a movement** that fails depending on the place: [petit-morceau.md](references/petit-morceau.md).
- **Too many copies, or someone tries while you fix**: [en-direct.md](references/en-direct.md). One folder, throwaway copies, files reloaded without closing the program, requests typed in the game.
- **Finding the defects** of an animation, a contact or a cutscene: [plusieurs-cameras.md](references/plusieurs-cameras.md).
