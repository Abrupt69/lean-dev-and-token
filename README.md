# Lean Dev and Token

**The lean method, for developing faster and spending fewer tokens.**\
From fog to method: hunting the tokens that solve nothing.

*[Français](LISEZMOI.md)*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/fil-en-sombre.svg">
  <img src="images/fil-en-clair.svg" alt="A tangled line becomes a straight line with seven steps: queue, snapshot, before, change, after, enter, done" width="100%">
</picture>

For one week, one person built a video game with two AIs. It moved fast. Then every step cost more than the last, and one version never ended.

This page tells what we saw, what we measured, and the method that came out of it. The method is packed as a skill for [Claude Code](https://code.claude.com/docs), with its tools. **We do not know yet how much it saves:** the "after" figures will be added here, good or bad.

[The story](#the-story) · [The figures](#what-the-figures-said) · [The method](#the-method) · [Install the skill](#install-the-skill)

## In thirty seconds
- **About 82% of our cost was context, loaded or reread.** Only 18% was writing.
- **An agent cost 4.3 times more after five days**, while we launched half as many.
- **Our largest measured leak: about 28% of the cost paid twice**, almost always because an agent had waited more than five minutes.
- Hence an indicator, [the token yield](en/lean-token/references/formule.md): memory × length × quality, like a machine's OEE. Ours is 70% at best.
- Making the tests faster worked, and the total still went up.
- The cause we settled on was not the model. **Nothing stopped us from starting something new before finishing.**
- So we turned our rules into programs: a queue, a lock, tests before and after, a way back.

## The story

**1. The fog, days 1 and 2.** No plan. We try, look, throw away. It costs little, and it is the right way to find a direction. The mistake would be to stay there.

**2. Everything at once, days 3 and 4.** Several agents work in parallel, the project swells, new features pile up on old ones. The human in charge feels it first:

> "Let's stop everything and take stock. It's going in all directions, isn't it?"

We took stock. We set no limit. The next day, faced with a nine-hour computation, he asks: "Couldn't we have put a rule there instead?" That sentence holds the whole method, but we had not seen it yet.

**3. We speed up the wrong thing, day 5.** Tests are slow, so we make them faster, up to 15 times. [The gains are real](TOOLS.md). Yet the daily bill keeps rising. We had improved one machine in the workshop, not the workshop.

**4. The same defect, twice, days 6 and 7.** In the game, some characters spin on the spot. The fix exists. But a second copy of the project never received it, so the defect comes back on screen. A fix only exists if it is everywhere the defect can appear.

**5. We finally measure, night of day 7.** We split the bill for the first time. Most of it is not work, it is rereading. And the version in progress has no reason to end: each new idea goes in, and each addition replays its tests.

**6. The click.** The human sums it up:

> "One task starts, one task ends. We see that it works, we move on to the next."

> "If not, we go back, and so on."

The second one is already a program. So we wrote it.

## What the figures said

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/agents-en-sombre.svg">
  <img src="images/agents-en-clair.svg" alt="From 22 to 26 December, agents launched per day fall from 166 to 82, while the average cost of an agent rises from 0.9 to 4.1 million weighted units" width="100%">
</picture>

| One week, two machines | Laptop | Desktop |
|---|---|---|
| Context, loaded or reread | 81% | 85% |
| Writing | 19% | 15% |
| Share of the cost due to agents | 66% | 80% |
| Agents launched | 311 | 370 |

A "weighted unit" is one token read without cache. The others follow [Anthropic's public price list](https://platform.claude.com/docs/en/about-claude/pricing): written to cache, 1.25 for 5 minutes or 2 for one hour; reread from cache, 0.05 on our models; written by the model, 5. This is not an invoice, and nothing says a subscription counts the same way.

*Corrected on 27 December: the first figures assumed 1.25 and 0.1 everywhere. Rereading therefore costs less than announced, and reloading after a wait costs more.*

We do not know why each agent became more expensive. A bigger project, longer missions, more tests to read: we cannot tell them apart.

## Five whys

| Why? | Because |
|---|---|
| Why did the version never end? | Its tests kept restarting. |
| Why did they restart? | The content changed while they ran. |
| Why did it change? | Every new request went into the open version. |
| Why did it go there? | Nothing separated this version from the next one. |
| Why was nothing separating them? | The rule was spoken. No program enforced it. |

The AI has its share of the blame: it accepted each addition, and never answered "that's for the next version".

## The method

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/methode-en-sombre.svg">
  <img src="images/methode-en-clair.svg" alt="Seven steps: queue, snapshot, tests before, change in a copy, tests after, enter as one block, done. A failure leads to a second attempt, then back to the queue" width="100%">
</picture>

Three rules hold it together.
1. **One open task.** What changes the project goes one after the other. What only reads it can run in parallel.
2. **Compare, before and after.** Old failures are known, so a new one stands out.
3. **Two attempts, then back.** We never repair on top of a repair.

### Tests in a cascade
From the quickest to the longest, stopping at the first failure: it parses, what we did works, what is linked to it works, the essentials work, then everything else in the background.

### Who does what

| Who | For what |
|---|---|
| The program | Count, compare, queue, lock, say yes or no |
| The AI | Understand, find the cause, write the fix and the program |
| The human | Direction, taste, priority, risk, "it's good" |

**If it can be written with "if" and "else", it is for the program.**

## The idea behind it: a lean for tokens
Lean manufacturing hunts for waste. Its words fit an AI project surprisingly well.

| In the factory | Here |
|---|---|
| Stock | Versions left open, work ready but not delivered |
| Relearning | Each agent rereads the project |
| Rework | The same defect fixed twice |
| Waiting | An agent in front of a test |
| Andon, the alarm cord | An alarm on spending |
| Poka-yoke, the mistake-proof part | A lock that refuses a second task |

A token is not waste in itself. **Waste is the token that changes neither the decision, nor the quality, nor what we keep for next time.** A check that avoids rework is worth its price.

This is not about writing shorter prompts or squeezing texts. There are three places to look:
- **the engine:** what does a token cost?
- **the agent:** is this token useful?
- **the workshop:** should this task have started at all?

A very thrifty agent still wastes everything if it does work already done elsewhere. This is why we start with the workshop, and why we count this way:

> **real cost = (first attempt + rework + checks) ÷ tasks that stayed good**

## On your project: DMAIC for tokens
The approach depends on neither the game nor the language. It is DMAIC, from lean six sigma, applied to tokens.

| Step | For us | Status |
|---|---|---|
| **Define** | Every step costs more, the version never ends | done |
| **Measure** | Reread or written, agents, per day | done |
| **Analyse** | Five whys: a rule nothing enforced | done |
| **Improve** | One task at a time, a lock, cascading tests | in progress |
| **Control** | Same counters, version after version | to come |

We ran the same counters on five projects by the same person. **Everywhere, 81 to 96% of the cost goes to loading and rereading context**, with the former price ratios; that calculation has not been redone. Overwritten work is a minority: 3 to 22% of code lines, on the four projects where we could count it. Reading is often necessary: we do not know yet which share is useless.

[The full guide](en/lean-token/references/dmaic.md) gives the commands, the leads and the four questions to ask before launching an AI.

## How much can be saved?
*Corrected twice on 27 December: we announced 8 to 15%, then 2 to 15%. The restart was assumed too light, and rereading twice too expensive.*

We replayed the week of work by computation, with [`atelier/gain-possible.py`](atelier/gain-possible.py). **This is an estimate, not a saving we obtained.**

| Lever | Share of cost | What it means |
|---|---|---|
| Shorter sessions, 200,000 tokens at most | **0 to 5%** | nothing if the session restarts with 125,000 tokens, which is what we observe after a summary; 5% if it restarts with 60,000 |
| Never letting an agent wait more than 5 minutes | **up to 28%** | computed ceiling: everything paid again after a wait; stopping and relaunching an agent has a cost too |
| The AI's starting baggage | about 6% | rules, tools and connectors, about 55,000 tokens carried at every answer; only part of it can go |
| The same text file reopened without having changed | next to nothing | we believed the opposite; reads through shell commands are not seen |
| Not launching a useless agent | **cannot be computed** | agents make up about 73% of the cost, but nothing tells afterwards which ones were useless |

A [November 2026 study](https://arxiv.org/abs/2611.20873) estimates about 60% less energy when starting a fresh session for each task, on a single engineer's sessions. Our figure is far lower: **the saving mostly depends on how light the restart is.**

These rows partly overlap: do not add them up. Shortening a session also has a risk, that of forgetting a decision. So our goal, half the cost, will not be reached by tidying up: it will mostly take **launching less useless work**.

## What we have not proven
- **The savings.** The method is a few hours old on this page's date, 27 December 2026.
- **Our main bet:** at equal quality, limiting open tasks saves more than shortening the AI's answers. If the figures say otherwise, we will write it.
- The method has been tried on one project only. No control group. The AI that wrote this page also took part in the work.

| To be filled in | Before | Goal | After |
|---|---|---|---|
| Agents over seven days | 678 * | under 340 | |
| Cost over seven days, millions of units | 2,040 * | under 1,020 | |
| Real cost per task that stayed good | not measured | falling | |
| Scrap rate (cost of rework and abandoned tasks) | not measured | 10%, then 5%, then 2% | |
| Blocking regressions after delivery | not counted | 0 | |

\* Over a little more than six days.

## We are not the first
- [Lean AI](https://github.com/Coinupbtc/lean-ai), by a quality engineer, measures lean wastes in an agent's token stream.
- [How Do AI Agents Waste Your Money?](https://arxiv.org/abs/2611.07238) removes 41 to 46% of the reasoning while largely keeping the results.
- [How Do AI Agents Spend Your Money?](https://arxiv.org/abs/2604.22750) shows that spending more does not guarantee better.
- [Token Reduction Is Not Cost Reduction](https://arxiv.org/abs/2607.12161) cuts tool-output tokens by 38.4% and sees the bill rise by 6.8%.

We read the abstracts of the three papers, not the full texts. What we add is a dated case: causes in the organisation, a measured cost, and programs that enforce the rules.

## Install the skill

The skill is called `lean-token`, with `lean-token-jeux` for games, `lean-token-web` for the web (on trial) and `lean-token-qualite` for quality (on trial).
The simplest first: [copy the instructions](INSTRUCTIONS.en.md) into Claude, with nothing to install. For the tools and the full method:

Download this repository, open a terminal in its folder, then:
```bash
mkdir -p ~/.claude/skills
cp -r en/lean-token ~/.claude/skills/
python3 ~/.claude/skills/lean-token/scripts/verifie.py
```
The third line checks the tools on your machine, in about a minute. Then, in Claude Code: `/lean-token`, or simply "the tests take too long". The French version is in `fr/lean-token`: pick one. The scripts print in French in both.

To try the lock on its own, from inside a git repository:
```bash
python3 /path/to/lean-token/atelier/une-tache.py installe
```

**Good for any project run with an AI**, even without code. For a game, a separate supplement: `cp -r en/lean-token-jeux ~/.claude/skills/`. Python 3.8 or later. Tried on Linux only.

## Read more
| Page | What is in it |
|---|---|
| [Instructions to copy](INSTRUCTIONS.en.md) | The text to paste into Claude and Claude Code |
| [DMAIC for tokens](en/lean-token/references/dmaic.md) | The approach step by step, on any project |
| [Lean methods for an AI](en/lean-token/references/methodes.md) | Muri, Mura, Muda, 5 whys, PDCA, takt, 5S, SMED: which one for which problem |
| [Expert cheat sheets](en/lean-token/references/antiseches.md) | Evidence instead of memory: a small model went from 2 to 9 right answers out of 10 |
| [Mistakes already paid for](en/lean-token/references/deja-paye.md) | Eleven mistakes that cost us, and what to do instead |
| [Checking the check](en/lean-token-qualite/references/rex.md) | Eleven mistakes we made with tests and checks, and five questions before saying "proven" |
| [The tools](TOOLS.md) | Every script, our before / after test by test, limits, sources |
| [One night on the tests](EXPERIENCE.en.md) | What worked, what gave nothing, our mistakes |
| [The proof](PROOF.md) | What we checked and how |
| [Who does what](en/lean-token/references/qui-fait-quoi.md) | Handing a repeated task to a program |
| [The cost formula](en/lean-token/references/formule.md) | One session, one wait, the token yield as a single percentage. Our largest measured leak: 28% |
| [The seven cases](en/lean-token/references/cas.md) | Slow tests or startup: signs, actions, pitfalls |
| [Read less](en/lean-token/references/lire-moins.md) | Old outputs being reread, and what Lean AI, Caveman and Token Optimizer teach us |
| [Large projects](en/lean-token/references/gros-projets.md) | Small closed versions, cascading tests |

## Licence
[MIT](LICENSE).
