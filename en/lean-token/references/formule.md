# The cost formula

The token is the **unit**, like the metre or the kilowatt-hour. The relative prices are the **coefficients**: read 1, written to cache 1.25, reread from cache 0.1, written by the model 5 (assumed, adapt them to your model). A token only means something within one model: each splits text its own way.

## 1. One session
A session of **n** answers starts with a baggage of **B** tokens and grows by **a** tokens per answer. The model writes **S** tokens in all.

**C = 1.25 [B + (n − 1) a] + 0.1 [(n − 1) B + a (n − 1)(n − 2) / 2] + 5 S**

The n² term is the snowball: twice the answers, four times the rereading of what was added.

## 2. The right length
Restarting costs B, going on costs more and more. The minimum per answer is at:

**n* = √(23 (B − a) / a)**, or about √(23 B / a)

This has the form of the economic order quantity, known in industry since 1913. Example: B = 160,000, a = 3,650, n* = 31 answers. The curve is flat around the minimum: do not cut a task in two for it.

## 3. One wait
A cache lasts a limited time. On our side: 5 minutes for agents, 1 hour for the main session. Each longer wait adds:

**1.15 × the context at that moment**

An agent holding 150,000 tokens that waits 6 minutes pays about 172,000 tokens again, for nothing.

## 4. The token yield
Modelled on overall equipment effectiveness in workshops: three rates, multiplied, give one percentage.

**Yield = M × L × Q** and **useful cost = Yield × total cost**

| Rate | Question | Calculation |
|---|---|---|
| **M**, memory | Was context paid again after a wait? | (cost − extra cost of waits) ÷ cost |
| **L**, length | Are sessions too long or too short? | cost at the right length ÷ cost without the waits |
| **Q**, quality | Did the work stay good? | 1 − scrap rate |

The cost of a task that stayed good becomes **K = useful cost ÷ (Yield × good tasks)**. At 50% yield, each task costs twice its useful cost.

On our side: **M = 78%**, measured. **L ≈ 96 to 98%**, estimated. **Q: not measured yet.** The yield is therefore at most about 76%. Fictional example: with 10% scrap it would be 0.78 × 0.97 × 0.90 = **68%**.

Limit: the yield does not see a useless task done well. "Should it have been launched?" stays a human question. And only compare measurements made with the same prices and the same model.

## What it gives on our sessions
One week, two machines, sessions of at least 10 answers. B, a, n and S are read from each session: the formula **explains** the cost, it did not predict it in advance.

| Sessions | Number | Total gap between formula and reality |
|---|---|---|
| Main, machine 1 / machine 2 | 196 / 170 | −0.1% / −0.1% |
| Agents, machine 1 / machine 2 | 422 / 447 | **−32% / −40%** |

The gap for agents showed what was missing: point 3. Over the same week, `memoire-perdue.py` finds **29 and 36% of the cost of agents** paid again after a wait, against 1% for main sessions. Overall, **about 22% of the spending**. Out of 2,114 agent answers without cache, 2,025 follow a wait of 5 to 60 minutes.

## Do
1. An agent **launches a long test and hands back**. A program waits, then wakes the main session.
2. A wait certain to exceed 5 minutes: end the agent with a short sheet, start a fresh one afterwards if needed.
3. Check your own cache lifetime: the table of `memoire-perdue.py` shows after which wait it is lost.
