# The cost formula

The token is the **unit**, like the metre or the kilowatt-hour. The relative prices are the **coefficients**: read 1, written to cache **w**, reread from cache **r**, written by the model 5. From [Anthropic's public price list](https://platform.claude.com/docs/en/about-claude/pricing) (27 December 2026): w = 1.25 for a 5-minute cache, 2 for one hour; r = 0.05 on Opus 5.6 and Sonnet 5.6, 0.025 to 0.1 on the others. Check again if the list changes. A token only means something within one model: each splits text its own way.

## 1. One session
A session of **n** answers starts with a baggage of **B** tokens and grows by **a** tokens per answer. The model writes **S** tokens in all.

**C = w [B + (n − 1) a] + r [(n − 1) B + a (n − 1)(n − 2) / 2] + 5 S**

The n² term is the snowball: twice the answers, four times the rereading of what was added.

## 2. The right length
Restarting costs B, going on costs more and more. The minimum per answer is at:

**n* = √(2 (w − r)(B − a) / (r a))**, which on Opus 5.6 is about √(48 B / a) with a 5-minute cache, √(78 B / a) with one hour

This has the form of the economic order quantity, known in industry since 1913. Example: B = 160,000, a = 3,650, one-hour cache: n* = 58 answers. The curve is flat around the minimum: do not cut a task in two for it.

## 3. One wait
A cache lasts a limited time. On our side: 5 minutes for agents, 1 hour for the main session. Each longer wait adds:

**(w − r) × the context at that moment**, that is 1.20 times with a 5-minute cache and 1.95 times with one hour, on Opus 5.6

An agent holding 150,000 tokens that waits 6 minutes pays about 180,000 tokens again, for nothing.

## 4. The token yield
Modelled on overall equipment effectiveness in workshops: three rates, multiplied, give one percentage.

**Yield = M × L × Q** and **useful cost = Yield × total cost**

| Rate | Question | Calculation |
|---|---|---|
| **M**, memory | Was context paid again after a wait? | (cost − extra cost of waits) ÷ cost |
| **L**, length | Are sessions too long or too short? | cost at the right length ÷ cost without the waits |
| **Q**, quality | Did the work stay good? | 1 − scrap rate |

The cost of a task that stayed good becomes **K = useful cost ÷ (Yield × good tasks)**. At 50% yield, each task costs twice its useful cost.

On our side: **M = 71%**, measured. **L ≈ 95 to 98%**, estimated. **Q: not measured yet.** The yield is therefore at most about 70%. Fictional example: with 10% scrap it would be 0.71 × 0.97 × 0.90 = **62%**.

**Before buying a second machine.** A machine at 50% OEE no longer keeps up: people often buy another one, when going from 50 to 75% gives half as much output again. With an AI, the temptation is to add agents. Raising M from 71 to 90% would give about 27% more work on the same budget, if the rest does not change and if tokens really are the limit. This is a calculation, not a result. And one more machine also brings its own breakdowns and scrap: an agent costs its start (55,000 tokens on our side), instructions to understand and a result to check. Two agents that are right 90% of the time, if independent, are both right in only 81% of cases.

Limit: the yield does not see a useless task done well. "Should it have been launched?" stays a human question. And only compare measurements made with the same prices and the same model.

## What it gives on our sessions
One week, two machines, sessions of at least 10 answers. B, a, n and S are read from each session: the formula **explains** the cost, it did not predict it in advance.

| Sessions | Number | Total gap between formula and reality |
|---|---|---|
| Main, machine 1 / machine 2 | 197 / 170 | +1.5% / +1.9% |
| Agents, machine 1 / machine 2 | 422 / 447 | **−38% / −47%** |

The gap for agents showed what was missing: point 3. Over the same week, `memoire-perdue.py` finds **36 and 44% of the cost of agents** paid again after a wait, against 2 to 3% for main sessions. Overall, **about 28% of the spending**. Out of 2,114 agent answers without cache, 2,025 follow a wait of 5 to 60 minutes.

That was a week heavy with agents. Over the whole history of one of the two machines, from 14 September to 27 December 2026, all projects together, the share paid again is **19%**.

*Corrected on 27 December: the first figures (22% paid again, 31 answers) assumed rereading at 0.1 for every model and a single price for writing to cache.*

## Do
1. An agent **launches a long test and hands back**. A program waits, then wakes the main session. **Never the same agent**: after 5 minutes its cache has expired and it pays for its whole context again. If the test fails, a new agent gets a short brief with the failing lines.
2. A wait certain to exceed 5 minutes: end the agent with a short sheet, start a fresh one afterwards if needed.
3. Check your own cache lifetime: the table of `memoire-perdue.py` shows after which wait it is lost.
