# Read less, without losing anything

A command output enters the AI's memory once, then it is reread **at every later answer**, until the next summary. A thousand log lines read early in a session are paid for until the end.

## Measure your own
```bash
cd ~/.claude/projects
python3 SCRIPTS/vieilles-sorties.py ./PROJECT-NAME --jours 7
```
On our side, one week, two machines: **16 and 21% of what is reread** comes from old outputs, almost always commands. With their first entry, about **12% of the cost** (1 token counted as 3.5 characters, an estimate).

## Do
1. **At the entrance**: the long output goes into a file. Read only the verdict, the exact error lines and the number of lines. The original stays, reopen it if needed.
2. **Never cut**: the person's request, a negation, a number, an error message, the code about to be changed.
3. **Answer first**, no preamble, no recap. In full sentences: the person must understand at once.
4. **Before an automatic summary**, write the one-page sheet. Afterwards, compare: what the summary lost is put back from the sheet.
5. **Watch two figures** given by the script: identical repeated calls and failed calls. If they rise, too much was cut.

## What others found
Pages read on 27/12/2026. Their figures, not ours, not reproduced here.

| Project | What we keep | Their measurement | Caution |
|---|---|---|---|
| [Lean AI](https://github.com/Coinupbtc/lean-ai) (MIT) | old outputs are lean's **inventory**; watch repeats and errors | 49% of everything its agent reads | a single agent; its live trial does not show a saving yet |
| [Caveman](https://github.com/JuliusBrussee/caveman) (Apache 2.0) | reducing what the AI **reads** pays more than shortening what it says; leave the request alone | 42.9% lower cost on 32 tasks; short style: 3% better than "answer concisely" | one run per task, the author's own benchmark |
| [Token Optimizer](https://github.com/alexgreensh/token-optimizer) (non-commercial use) | checkpoint before the summary, then put back what is missing | estimates in dollars | not a line of code taken |

One study says the opposite when too much is cut: 38% fewer tool tokens, a bill 6.8% higher (arXiv 2607.12161). **Measure your own, by the cost per task that stayed good.**

## What we left out, and why
- **Telegraphic style**: little to gain here, writing is only 13 to 16% of the cost, and it is harder to understand.
- **A program placed between the AI and its provider**: it sees everything go by. Each person decides; a skill should not install it.
- **Choosing a smaller model by itself**: an interesting lead, their result is still provisional.
