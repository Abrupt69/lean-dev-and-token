# Mistakes already paid for

They cost us time or tokens. Read before a large piece of work: two minutes, so as not to pay for them a second time. "Not measured" means the cost was felt, not proven.

| The mistake | What it cost | Do this instead |
|---|---|---|
| **Too many sessions open**: up to five on each of the two machines | not measured; duplicate work, decisions crossing each other | one open task at a time; in parallel, only what shares nothing |
| **Copies of the project everywhere** | not measured; a fix made in one copy, missing from the other | a single reference copy; a working copy is thrown away once its batch has gone in |
| **Hundreds of agents**: 678 in one week | about 83% of spending over four days | alone by default; an agent only for short, independent work |
| **Agents waiting for a test** | 28% of the cost, in context paid for twice | the agent ends, a program waits, the main session reads the result |
| **A wait that finds itself** (`pgrep -f` matches its own line) | a command forgotten for four days | wait for a process number; review every wait older than an hour |
| **Tests ahead of or behind the program** | 12 to 20 minutes of waiting per run | a test changes with what it watches; an error at startup stops it at once |
| **A test that is right alone, wrong in the whole** | a save system that passed 51 checks and did not start for real | one run in the real place before delivering |
| **The full series after every edit** | hours per version | a cascade, then the series once |
| **A new session waiting for a click** | work stopped for as long as the person is away | ten minutes, then carry on in the current session |
| **Comparing two figures that follow different rules** | a 30% rise that would have passed for a 5% drop; two quotas mixed up | same price list, same account, recount both |
| **A version that welcomes every idea** | it never ends | small closed versions; ideas go into a queue |
| **A heavy test started without looking at memory** | the machine frozen for 25 minutes, as its log shows | `poids.py garde`; only say "the machine is free" once everything is finished |

**The common lesson**: almost all of them were already known or written down somewhere. A written rule is not enough. When the same mistake comes back, a program has to block it ([methodes.md](methodes.md)).
