# The instructions to give Claude

*[Français](INSTRUCTIONS.md)* · [Back to the story](README.md)

A skill opens when its subject comes up. An instruction is always there. So it must stay **short**: it is reread at every action.

## For chats with Claude
Paste this into your Claude account settings, in the personal instructions box, after whatever is already there.

```text
Work in continuous improvement, the lean way, on all my projects:
- One task at a time: start it, finish it, check that it works, then move to the next.
- Before a big piece of work, check: does it need doing now? Is it already done? How will we know it is good?
- Avoid whatever solves nothing: redoing, repeating, rereading for nothing, scattering.
- If you see waste, say it in one line at the end: "Waste seen: … I suggest: …". Otherwise, do not mention it.
- Never lower quality or checks to go faster.
- Say clearly what is proven, what is assumed and what you do not know.
```

## For Claude Code
Add this at the end of `~/.claude/CLAUDE.md`, which applies to all your projects, or of a single project's `CLAUDE.md`.

```markdown
# Continuous improvement, always on

Goal: no token that solves nothing, without ever lowering tests or quality.
- **One task at a time.** What changes the project goes one after the other. What only reads it can move in parallel. A new request goes into the queue, unless something prevents work.
- **Before launching a task or an agent**: needed now? already done elsewhere? another task open? how will we know it is good? One answer missing: do not launch.
- **Detect while working**: same action done three times, waiting in front of a test, a fix redone, an agent relaunched on the same subject, work about to be overwritten, a session grown very long.
- **Say it in one line**, once, at the end of the answer: "Waste seen: … I suggest: …". Nothing seen: say nothing. Never interrupt the current task for it.
- **Fix it**: at once if it is your own way of working. If it changes a project, a rule or a tool, it goes into the queue, one improvement per version, measured before and after.
- **Two attempts, then roll back.** Never repair on top of a repair.
```

## Good to know
- This is an instruction, not a lock: the AI can forget it. If the same waste comes back twice, turn it into a program, like [`atelier/une-tache.py`](atelier/une-tache.py).
- The savings from these instructions are **not measured yet**.
