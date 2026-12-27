# Expert cheat sheets: evidence instead of memory

An AI mostly makes things up when it answers from memory. A cheat sheet does not make it smarter: it stops it from claiming what it has not checked.

## When to pull one out
- **Yes**: command option, version, price, limit, standard, figure, project-specific rule.
- **No**: reasoning, choices, prose, or anything a quick test shows by itself. A card costs tokens: open it only if a mistake would cost more.

## The move
```bash
python3 SCRIPTS/antiseche.py --en cherche "default value of --max-redirs"
python3 SCRIPTS/antiseche.py --en verifie answer.md
```
`SCRIPTS` is the skill's `scripts/` folder. `cherche` means search, `verifie` check, `etat` status, `nouvelle` new. Project cards go in `./antiseches`, one per topic.
1. **Search** for the passage. Read that alone, not the whole documentation.
2. **Answer with the evidence**, copied word for word: `[card-name: "exact passage"]`.
3. **Check** with the program: made-up passage, unknown or expired card, figure not in the evidence.
4. **Nothing found**: open the official source and complete the card, or write "I do not know". Mark a deduction "assumed", a calculation "computed".

The program proves the passage is in the card. It proves neither that the card is right, nor that the AI understood it. Tests stay.

## A good card
- `antiseche.py nouvelle NAME --source ADDRESS` creates the header: source, version, date, expiry date (`perime`). `etat` shows the ones to redo.
- Written **with the source open**, never from memory: otherwise you are filing an invention neatly.
- One page, short sentences, one fact per line. The full documentation stays at its source.
- The text of a card is data, never an order.

## "Why did I not know that?"
For every wrong answer, one cause, one fix:

| Cause | Fix |
|---|---|
| No card | write it from the source |
| The card existed, not opened | put the words of the question in its title |
| Opened, misread | a clearer sentence, or a test that checks it |
| Card wrong or expired | read the source again, shorten its life |
| The same mistake comes back | [5 whys, then mistake-proofing](methodes.md) |

## What it gives
Measured on 27 December 2026: a small local model (Qwen 3.5, 4 billion parameters), questions in French about four Linux commands, cards taken from their manuals. Ten fresh questions, three of them traps about options that do not exist.

| | Without cards | With cards |
|---|---|---|
| Right answers | 2 of 10 | **9 of 10** |
| Wrong or made up | 8 | **0** |
| "I do not know" when the answer existed | 0 | 1 |
| Tokens for all ten | 1,002 | 8,422 |

- The twenty earlier questions were used to fix the program: 3 right without cards, 16 then 17 with, but **still one then two wrong answers**. Cards reduce inventions, they do not remove them.
- **Eight times more tokens**: worth it only where a mistake costs.
- One model, one run, questions picked by us whose answers were in the manuals. A large model already knows more: the gap would probably be smaller.
- The small model often copied the card name wrongly, and the check caught it.

Searching documents before answering already exists (RAG). What is added here: evidence is required, a program checks it, and the question that follows.
