---
name: lean-token-qualite
description: The lean-token supplement for quality and continuous improvement. Load it when there is a file of measurements or defects and someone asks for a Pareto, an OEE, a control chart, a Cp or Cpk, or a gage R&R, when preparing a DMAIC or an A3 with figures, or when you need to know whether a test or a check really proves anything. The program calculates, the AI explains, the person decides. For tokens, agents and the 5 whys, use lean-token.
---

# Lean Token, quality supplement

**The program calculates, the AI explains, the person decides.** Never redo these calculations in your head, never fill in missing data. The `lean-token` skill must be installed next to it.

**On trial.** Correct on published examples, not yet tried on a real project. The commands and their answers are in French.

| Question | Command (in `${CLAUDE_SKILL_DIR}/scripts/`) |
|---|---|
| Where to start? | `python3 pareto_trs.py pareto defects.csv --cause cause --quantite count` |
| Where does machine time go? (OEE, "TRS" in French) | `python3 pareto_trs.py trs shifts.csv` |
| Can the measurement be trusted? | `python3 rr.py study.csv --piece part --operateur operator --mesure value --tolerance 0.5` |
| Is the process stable? | `python3 carte_capabilite.py data.csv --valeur diameter --groupe sample` |
| Does it hold the tolerance? | the same, with `--mini 9.9 --maxi 10.1` |

The CSV can come straight from Excel (comma, semicolon or tab; decimal point or comma), column names on the first line. Remove thousands commas first: `1,234` is refused in a comma-separated file, and read as 1.234 in a semicolon one. The OEE file needs these columns: `requis_min` (planned production time), `arrets_min` (stops), `cycle_ideal_s` (ideal cycle time), `pieces` (total count), `rebuts` (rejects).

**In order**: the measurement (R&R), then stability (chart), then capability (Cp/Cpk). A Cpk on a doubtful measurement or an unstable process means nothing.

## Reading the answer
- **REFUSÉ** (refused, code 2): data is missing or contradicts itself, the line is given. Have it corrected at the source.
- **PAS STABLE** (not stable, code 3 if a tolerance is given): no Cp/Cpk. Find out what happened at those points, do not delete them to get a figure.
- **À regarder** (worth a look), **FRAGILE** (weak), **ATTENTION** (warning): pass it on to the person, with the figure.
- Say what the figure shows, then what it does not show. A Pareto says where to look, not why. The cause comes from the shop floor, and the decision belongs to the person.

## Traps
- **OEE**: the total is weighted by time, never the average of OEEs. Performance above 100%: the ideal cycle or the stops are wrong. `requis_min` leaves out breaks and planned stops: state the rule before comparing two workshops.
- **Pareto**: a clear Pareto ("net") means the first cause weighs at least one and a half times an equal share. That is our own rule, to catch the eye. Counting by number, cost or time changes the order. Ask which one matters.
- **Cp/Cpk or Pp/Ppk**: the first uses short-term variation, the second overall variation. Always say which. Both assume a bell curve, which the program does not check.
- **Groups**: parts taken one after the other, one name per sample, in time order. Mixing two machines hides the problem.
- **False alarm**: over 25 points, a stable process is wrongly refused about 1 time in 10 (single values) or 1 in 5 (groups of 5). A signal calls for a search, it is not proof.
- **Silence**: with 25 single values, a shift of one standard deviation goes unseen 7 times out of 10. "No signal" is not "nothing moved".
- **R&R**: pick parts that cover the full normal variation. Parts that are too alike give a good gage a bad R&R.
- Company data: keep it local, remove people's names before showing a result.

## Checking the check
Before saying "proven", "good" or "refused", read [rex.md](references/rex.md): eleven mistakes we made and five questions.
- **Whoever is judged picks neither the faults nor the tests.** A program puts the faults in, and someone else tries it with real files.
- **A test that varies on its own is a bad gage.** Replay the previous state before blaming the change.
- **Look at which check refuses**, not only "refused". Write from what is there, not from what was planned.

## What is proven, what is not
- The calculations were compared once with examples published by NIST, Minitab, SAS, JASP, qcc and oee.com, and match them (Python 3.12).
- The tests supplied use our own made-up examples. In the first version they saw 349 of 375 faults put in by a program; the others were judged harmless. A review done as a real user then found five defects these tests were not looking for, now fixed. Run again after any change: `python3 "${CLAUDE_SKILL_DIR}/essais/verifier.py"`.
- **Not proven**: time or tokens saved, and use on real data.
- **Not done**: drawn charts, attribute charts (p, np, c, u), groups of different sizes or above 10, nested R&R, data that does not follow a bell curve.

## When to go elsewhere
- 5 whys, DMAIC and A3: `lean-token`, sheets `references/dmaic.md` and `references/methodes.md`.
- 8D, FMEA, control plan, audit: [Quality-Engineering-Skills](https://github.com/rbraga01/Quality-Engineering-Skills), MIT licence, guides without calculation.
- What these programs do not do: [mfgQC](https://github.com/cjbrant/mfgQC), MIT licence. It needs pandas, SciPy and others installed: ask first.

By Dorian Boyer, MIT licence.
