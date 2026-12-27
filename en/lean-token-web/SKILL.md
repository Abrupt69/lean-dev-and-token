---
name: lean-token-web
description: The lean-token supplement for websites and applications, mostly C#/.NET with Angular and PHP with MySQL. Load it when the whole test series restarts after every small edit, when compiling or the test database keeps you waiting, or when you need to know which tests to run after a change. For tokens, agents and tests in general, use lean-token.
---

# Lean Token, web supplement

The method is in `lean-token`: measure, change one thing, prove. Here, one command to avoid running the same tests a hundred times. The `lean-token` skill must be installed next to it.

**On trial.** Tried on small made-up projects, not yet on a real application. Start on a copy. The command speaks French.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/devrapide" -p PROJECT_FOLDER essais
```

| Command | What it does |
|---|---|
| `mesure` | Where the time goes: compiling, database, screens, tests one by one |
| `essais --liste` | Says what would run and why, without running anything |
| `essais` | Runs only the tests linked to the change; at the slightest doubt, all of them |
| `essais --tout` | The full series. **Before every delivery, always** |
| `cote-a-cote` | The full series, in parallel as far as the machine allows |
| `veille` | Runs the right tests again each time a file is saved |
| `base prepare`, `remet`, `arrete` | Prepare, reset, stop a throwaway test database, never the real one |
| `bilan` | Before / after, even when disappointing |

**In order**: `essais --liste`, check that the choice makes sense, `essais` while working, `essais --tout` before delivering, then `base arrete` so nothing stays open.

## What is proven, what is not
- **C#/.NET, PostgreSQL, Angular**: on a made-up project, 34 faults put in on purpose, all seen by `essais` as well as by the full series. The last series of faults was cut before the end.
- **PHP, MySQL**: the right subject is chosen for 30 faults out of 30, but **no PHP test has run**.
- **On a real C#/Angular application (702 test files), no gain**: 11 past changes replayed on 27 December 2026, 11 times "run everything", after about 20 s of computing. No fault hidden, but nothing saved: the tool sees too many links, mostly to database migrations.
- **So the time saved is not proven.** On the made-up project too, there was too much spread between runs. Start with `essais --liste`: if it always answers "TOUT" (everything), do not use it.
- Linux, Python 3.9 or later. The project's tools (.NET, Node, PHP, database) must already be there: if one is missing, ask, install nothing.

## Pitfalls
- A link the tool cannot see (a call through a constructed name, a setting read at startup) can make it miss a test. That is why the full series stays mandatory.
- Never on a real database, never with real passwords.
- After touching the scripts: `python3 "${CLAUDE_SKILL_DIR}/scripts/verifier.py"`.

By Dorian Boyer, MIT licence.
