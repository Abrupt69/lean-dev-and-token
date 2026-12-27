# Checking the check: what our lessons learned taught us

Read before saying "proven", "good" or "refused". All of it comes from two real projects, a large piece of software and this skill. Measured, unless stated. Mistakes of method (agents, sessions, versions) are in `lean-token`, sheet `references/deja-paye.md`.

| What happened | What it shows | Do this |
|---|---|---|
| 13 faults chosen by the AI: 13 seen. 375 faults put in by a program: 261 seen | whoever picks both the faults and the tests is marking their own work | let a program put the faults in, then fill the gaps (here, 349 of 375) |
| All tests good, and five defects found in a few minutes of use, one of them "1,5" silently read as "1" | a test watches what the program does, not what it should have done | have someone who did not write it try it, with files as they really arrive |
| Examples with round figures: multiplying or dividing by 1 gives the same | a mistake can hide in the example | at least one example with no 0 and no 1 |
| Nobody checked the number of the point reported | a right total can point to the wrong line | check where, not only how many |
| Our own examples alone do not say the formula is the right one | you can be wrong twice in the same way | a published result for the formula, our examples for the tests |
| A part broken on purpose was refused, but by a randomly drawn test | a refusal by luck proves nothing | look at **which** check refuses, and why |
| Some checks varied on their own: good batches refused for nothing | that is a failed gage R&R, applied to a test | replay the previous state too, several times, before blaming the change |
| A visible defect was stopped by a before / after picture, by no test | what can be seen is checked by eye | one picture looked at, on top of the figures |
| The report announced a piece that was never put in: that step had refused, the rest went on | the intention was described, not the result | a step that refuses stops everything; write from what is there |
| Tests filed as "ahead" of the program were behind it | a supposed cause passes for a fact | look at the history before filing |
| A cost announced ten times lower than usual, but on work already half done | two right figures, one wrong comparison | compare the same work, or say so next to the figure |

## Before saying "proven"
1. The formula finds a published result.
2. The tests see faults put in by a program.
3. Someone else has used it, with real, untidy files.
4. You know which check refused, and it still refuses when you try again.
5. What has not been checked is written next to it.

**Limit**: two projects, one team. These are markers, not laws.
