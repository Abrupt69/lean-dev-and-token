# A token saved is not always a token well used

*[Français](SYNTHESE.md)* · [Back to the front page](README.md)

By Dorian Boyer, continuous improvement engineer.

When people work with an AI, they try to **save** tokens. But spending less is not the same as spending well. Skip a review or a check and the count goes down, but sometimes the work then has to be redone. You can even end up paying more: in one [study](https://arxiv.org/abs/2607.12161), cutting tool-output tokens by 38% raised the bill by 6.8%.

So the right question is not "How many tokens did we cut?" but "**How many did real work?**"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/cent-en-sombre.svg">
  <img src="images/cent-en-clair.svg" alt="Out of 100 tokens paid for: before, at best 73 did real work; since, at best 97" width="100%">
</picture>

## Three kinds of tokens
A token is a small piece of text the AI reads or writes. It is what you pay for. Every token falls into one of three categories:

| | What happened | At the office |
|---|---|---|
| **Well used** | We paid for it, and it moved the work forward or prevented a mistake | rereading a contract before signing it |
| **Truly saved** | We did not pay for it, and we never missed it | canceling a pointless meeting |
| **Wasted** | We paid for it, and it achieved nothing | rereading the whole file after every break |

**The trap is the false saving.** You skip a check, the count goes down, and everyone is happy. Then the mistake comes back, the work has to be redone, and you end up paying more than you would have in the first place. What you saved up front, you pay for later: those tokens belong in the "wasted" category.

## Where waste comes from
Japanese manufacturing names three problems. The first two are causes; the third is what you actually see.

| | What it is | With an AI |
|---|---|---|
| **Muri**, overload | asking for too much at once | too many agents, too many open topics, oversized conversations |
| **Mura**, unevenness | working in fits and starts | launching everything at once, then waiting |
| **Muda**, waste | work that adds nothing | rereading, redoing, doing the same job twice |

Tackling Muda while ignoring Muri and Mura is like mopping the floor with the faucet still running.

## The number that reveals it: OEE
In a factory, **OEE** (overall equipment effectiveness) measures the share of planned time a machine really spends making good parts. We borrowed the idea for AI: of everything we paid for, how much did real work? Multiply three rates, one per question:
- **Memory:** did it have to reread everything after a wait?
- **Length:** is the conversation the right size?
- **Quality:** did the work hold up? This is the rate that exposes false savings.

## The approach: DMAIC
DMAIC is a five-step improvement method. Each step answers a question, and you don't jump to a solution before you have measured. Here is how it went for us, over one week, on a video game built with two AIs:

| Step | The question | Our case |
|---|---|---|
| **D**efine | What is the problem? | Each step costs more than the last, and one version never gets finished |
| **M**easure | Where does the money go? | 82% of the cost goes to loading or rereading context; 28% of the cost is paid twice |
| **A**nalyze | Why? | Nothing stopped us from starting something new before finishing what was open |
| **I**mprove | What should change? | One task at a time, a program that waits so the AI doesn't have to, and tests run from fastest to slowest |
| **C**ontrol | Do the gains last? | In progress: we repeat the same measurements with every version |

Before that, we had made some tests up to 15 times faster. Spending kept rising anyway: we had improved one step without looking for the cause.

[DMAIC for tokens, step by step](en/lean-token/references/dmaic.md)

## Back to the first question: when, and how much?
OEE tells you whether tokens do real work. What was still missing: **when it will be done, and what it will cost**.
- **Takt**: the budget left, divided by the tasks still to finish. That is what you can spend per task.
- **The estimate**: compare actual time with announced time on past tasks, then correct the next announcement. It gives time, cost and usual quality. With no past task, it says nothing.
- **The loop**: after each version, look for where the gap comes from, improve one thing, and redo the estimate.
- **SQDCEP**: at the end, six lines to follow the project. Safety, quality, delivery, cost, environment, people.

Other tools already estimate time or cost. Here, the estimate is connected to the whole approach. **It is not proven yet**: that takes about twenty recorded tasks. [The details](en/lean-token/references/methodes.md)

## The tool that came out of it
We turned this method into a **skill**: a set of instructions the AI looks up on its own when it needs them. It is called **Lean Dev and Token**. It is free and works with Claude Code.

You talk to the AI as usual. Just say "this is taking too long" or "this costs too much," and it follows three rules:
1. **Measure** where time and tokens go, using small programs rather than gut feeling.
2. **Tackle one cause**, the biggest one, then compare before and after.
3. **Keep what works, undo the rest**, and never drop a check just to go faster.

The base skill works for any project, even one without code. There are three add-ons: one for video games, one for websites and applications, and one for quality. The last two are still experimental. Prefer not to install anything? [Just copy the instructions](INSTRUCTIONS.en.md).

## Where we stand
Before, the yield was 73% at best. Over the first 16 hours of the method, it was 97% at best. We say "at best" because quality is not measured yet, and it can only bring these numbers down.

**This is not proof yet.** The count is partial and covers less than a day. We also launched far fewer agents during that time, which explains most of the increase. Comparing like with like, we estimate the saving at about 3%. We will add the next numbers, good or bad.

**The takeaway:** before asking "How do we spend less?", ask "What did real work, and what will we end up paying for again?"

[The full story and the numbers](STORY.md) · [How the yield is calculated](en/lean-token/references/formule.md)
