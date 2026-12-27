# Who does what: the machine repeats, the AI thinks, the human decides

Read this when a project run with an AI costs too many tokens, or when the AI spends its time launching, waiting and rereading.

## The idea
A model that repeats a known task pays for its rereading every time. A program is paid for once, when it is written. So we separate what repeats from what needs thought.

**The test: if it can be written with "if" and "else", it is for the machine. If it needs thought, it is for the AI. If it is taste, risk or money, it is for the human.**

| Who | For what | Cost | Known weakness |
|---|---|---|---|
| Program (processor) | count, compare, check, keep a queue, hold a lock, launch tests, say yes or no | electricity | only sees what it was taught to look at |
| Small local model | summarize a log, sort texts, extract to a set format | electricity | makes mistakes: check the format by script, never let it decide |
| Large model | understand a request, look for a cause, design, write the fix and the program | tokens | rereads its whole context, may skip a step |
| Human | direction, taste, priority, "it's good" | their time | to be disturbed only for that |

## Handing a task to the machine
1. **Spot it**: the AI did the same thing three times, or it waits, or it rereads a long output.
2. **Write the rule** as "if / else", with a limit on attempts and a way back.
3. **Write the program**, with a short output: what fails, not everything else.
4. **Put a fault back on purpose**: it must see it.
5. **Make it mandatory** when forgetting it is expensive (a lock, a git hook), not just written in an instruction.
6. **Measure again** the share of rereading. No gain: remove it.

## The algorithm of a task
```
WHILE the queue is not empty:
    take the first request; take a snapshot of the project; look for what is linked
    tests BEFORE
    REPEAT twice at most:
        change it in a copy; tests AFTER
        IF no more failures than before: leave the loop
    IF still broken: throw the copy away, say so, put it back in the queue
    ELSE: bring it in as one block
        IF the essentials work: DONE
        ELSE: go back to the snapshot, put it back in the queue
```

## The wastes, AI version
| Waste | What you see | What to try first |
|---|---|---|
| Stock | an open version, batches ready but not delivered | close the version, limit open tasks |
| Relearning | each agent rereads the project | do it yourself, or give the useful lines |
| Waiting | an agent stuck in front of a test | a script behind, read the verdict at the end |
| Rework | the same defect fixed twice | one copy, one test that sees it |
| Needless processing | replaying everything, rereading everything | cascade, short output |
| Changing subject | one request interrupts another | a queue |

Three levels not to confuse: the **engine** (price of a token, not our business), the **agent** (is this token useful?), the **workshop** (should this task have started?). Begin with the workshop.

## The measure that counts
Real cost = (first attempt + rework + checks) ÷ tasks that stayed good. `scripts/cout-par-tache.py` computes it. A repair is noted `reprise_de`. Compare at least five tasks on each side, of similar size: one good task proves nothing.

## What studies say (abstracts read on 27 December 2026, preprints)
- Tokens read dominate, and spending more does not guarantee better: arXiv 2604.22750.
- 41 to 46% of the reasoning removed, performance largely preserved: arXiv 2611.07238.
- Fewer tokens is not cheaper; think in cost per successful task: arXiv 2607.12161.
- Our own hypothesis, **not proven**: limiting open tasks saves more than shortening answers.

## Our case, 27 December 2026
- **Measured**, one week, two machines: 84 to 87% of the cost was context loaded or reread, 64 to 80% came from agents, about 680 agents. Cost weighted by assumed price ratios.
- **Handed to the machine**: a "one task at a time" lock, a spending alarm, a map of the links in the code (482 files in 2 s), a counter for an animation defect (7 faults before, 0 after, on 10 bodies), the request queue.
- **In progress**: the full chain of tests before and after.
- **Not proven yet**: the drop in tokens. To be filled in after the next version, with the same script.
