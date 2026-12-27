# Large project: deliver small, test in a cascade

Read this when a version never ends, when the test series goes over 30 minutes, or when several jobs move at the same time.

## The signs
- The version has been "almost done" for days, and its list keeps growing.
- The full series restarts at each addition.
- Agents wait for tests, relaunch them or reread them.
- A failure can come from ten changes: you search instead of fixing.

## The method
1. **Close the version.** Once its tests start, nothing gets in. New things go to the next one.
2. **Cut it up.** One subject per version, cut again if needed. Two pieces that only work together stay together. Do not cut when replayed tests cost more than the wait avoided: ten mini-versions with 15 minutes of tests make 2 h 30.
3. **Prepare aside.** Each following batch waits in its own git commit. Pour in one batch, test it, deliver it.
4. **Test in a cascade**, stop at the first level that fails, resume at the same level:

| Level | Question | Order of magnitude |
|---|---|---|
| 1 | Does the program parse without errors? | seconds |
| 2 | Does what we just did work? | one to a few minutes |
| 3 | Does what is linked to it still work? | a few minutes |
| 4 | The essentials: start, save, resume, the basic actions | a quarter of an hour at most |
| 5 | Everything else, behind, once per version | nobody waits |

5. **Sort the failures.** Blocking: a crash, damaged data, a program that does not start, a path that can no longer be finished. The rest is noted for the version of its subject, and stated at delivery.
   A failure is not always a bug: if the program changed on purpose, the test is updated, in the same commit. If it no longer checks anything useful, remove it and write why.
6. **Let the machine work.** A script launches, records, and replays the failures once. Nobody waits in front of it. Read the list at the end.
7. **State the duration before launching.** Above 30 minutes, first look for what to cut.
8. **Write the lessons-learned entry** and choose a single hunt for the next version.

## Finding what is linked (level 3)
- Who calls the changed file, who reads the same data, which test opens them: with a tool or a search in the code, not from memory.
- A name built at run time escapes the search. Level 5 is there for that: a failure only it finds is a link to add.
- Proof that the cascade sees well: put a fault back on purpose. Level 2 or 3 must find it.

## What we measured, and what we do not know yet
A Godot game that loads a city, 4-core, 8-thread desktop, 27 December 2026.
- **Measured** (durations of a run already done): 105 tests, 3.8 h of computation, so about 1 h 55 in two halves side by side. In a full series, climbing every flat takes 63 min and walking the streets 34 min.
- **Estimated**: 15 essential tests, about 15 min before deciding, instead of about 1 h 55.
- **Not proven yet**: the gain of the whole cascade. To be filled in after the first version delivered with it.
