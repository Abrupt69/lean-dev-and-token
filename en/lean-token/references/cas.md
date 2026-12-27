# Measure, choose, prove: the detail

Read part 1, then **a single** case, then part 3. Case 8 (the AI spends) is on the main page of the skill.

## 1. Measure where the time goes
The scripts are in `${CLAUDE_SKILL_DIR}/scripts/` (if that name shows up as is: the `scripts/` folder next to this file). They print their messages in French. Example, with `DOSSIER_DE_TRANSCRIPTIONS` = transcript folder and `nom-du-lanceur` = name of your test launcher:
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/ou-passe-le-temps.py" DOSSIER_DE_TRANSCRIPTIONS --depuis 24 --essais "nom-du-lanceur"
```
- Claude Code transcripts are `.jsonl` files, usually under `~/.claude/projects/`. Take the project's folder, not everything.
- Without transcripts: run each command through `ou-passe-le-temps.py --note temps.tsv -- COMMANDE` (your command), then read `temps.tsv` with the same script. It flags « dort ou attend » (sleeping or waiting): at least 5 s, with less than a quarter of it spent computing. Then look for the hidden sleep, the fixed delay, the network or the lock.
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
- **Pitfall**: a wrong rule is wrong everywhere at once. Compare with a part already explored, put faults back, walk a real body. Method and evidence: [marquer.md](marquer.md).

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

## 6. Report, even when disappointing
| What | Before (median, spread) | After (median, spread) | Runs | Same result? | Kept? |
|---|---|---|---|---|---|

Add: machine and date; number of checks before and after; fault put back on purpose, caught or not; what was undone and why; what was not tried. Each number says whether it is **measured**, **documented** (source) or **reported** (source). A zero gain is written "no gain".

## The safeguards, in full
- No test removed, emptied or made more tolerant to save time. Count the checks before and after: same number.
- Whoever writes the fix does not edit the test that judges it. If the test is wrong, say so and fix it separately.
- A test only passes if it really ran: code 0, **and** its end line ("FINI", meaning "done") present, **and** no error displayed.
- After speeding up a test, **put a fault back on purpose**: the test must catch it. Then remove the fault.
- A test counts in steps, not in seconds. "While less than 15 s" checks less on a busy machine, and still says "passed". The time limit is a safety net: reaching it is a failure.
- **Tidy up at each version**: an outdated test is updated; it is removed only if what it checks no longer exists or is already checked elsewhere, with the reason written down. Slow or flaky does not mean outdated.
- The **full series** runs once per version, skipping nothing. If it is long, the essentials and the affected tests go first and decide the delivery; the rest follows behind, and its failures are written down, never hidden (see case 6).
