# Improving at every version (lessons learned)

What cost time, why, and what we change. One file per project, `REX.md`, next to the shared instructions (never in this skill: it holds the project's details).
1. **Before a version**: read the rules at the top of the file and its last three entries.
2. **After each version**, or as soon as more than 15 minutes went for nothing: an entry of five lines at most. What happened, the cost (measured, or "not measured"), the cause, what we change, and how we will see it works.
3. **One improvement per version**: the biggest measured item, proven as in [cas.md](cas.md), part 3. The others wait in a list.
4. **At the next version**, measure again. Proven gain: keep. No gain: remove, and write it down.
5. **The same cause comes back twice**: the written rule was not enough. Turn it into a check in a script.
6. **Whoever is judged does not choose the judge**: the indicator, the tests and the threshold are set beforehand, and the AI does not change them to succeed.
7. A lesson that holds for any project moves up into this skill, in one line, replacing a less useful one. The skill must not grow.
- **Pitfall**: spending more time improving than delivering. An entry takes five minutes, and it never delays a version that is ready.

## The starting review: the skill joins a project already under way
The project has already made mistakes, and they are written in its history. Better to read them once than to make them again. Offer it on first use; the person says yes or no.
- **The first time, the log is empty**: `devis.py` and `cout-par-tache.py` have nothing to say. This is normal, do not dig: they become useful after a few logged tasks.
- **Not allowed to write in the project** (read-only, or no yes yet): give the text of the review in the reply, without creating a file.
1. **Measure with the scripts, without re-reading everything**: `ou-passe-le-temps.py`, `ou-partent-les-tokens.py`, `memoire-perdue.py`, `ce-qui-reste.py`. Give all four the same period, `--jours 30` for example, otherwise the totals cannot be compared. This is the starting yield: without it, no gain can be proven.
2. **Look for what keeps coming back**: in the Git history and the log, the same defect fixed twice, the same file touched again and again, tests rerun for nothing.
3. **Write `REX.md`**, or offer it in the reply: five lessons at most, each with its evidence (commit, measurement or date). Without evidence: "assumed".
4. **Start the log**: past tasks whose start, end and result are known. If no first guess was noted at the time, they give no coefficient. Do not invent one.
5. **Offer a single improvement**, for the biggest loss. Measure again at the next version.

**Look at the machine too**, read-only: cores, free memory, disk, tools already there, local AI already installed. Then say in three lines what can be done on the spot:
- **Without asking**: count, sort, compare, search, run the tests. A script costs no tokens.
- **With a clear yes**: install a tool, hand simple tasks to a local AI already present, leave a program running in the background. Say what it is for, the space it takes, and what is lost by saying no.
- **Before any heavy work**: `poids.py garde MB -- COMMAND`. It refuses if there is no room and stops before the machine is saturated. The machine serves the person first.

- **Limit**: thirty minutes at most, set beforehand. Read-only. For a project of a few days, skip it.
- **Not proven yet**: how much this start saves. Record it on the first projects.
