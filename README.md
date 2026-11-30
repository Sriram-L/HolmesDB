# HolmesDB

_A personal notebook for competitive programming._

Short, honest logs of solved problems. Clean, reusable notes on the ideas behind them. Everything lives in plain files, so it stays yours.

---

## Adding an entry

There are three kinds of entries. Each starts from a template — pick one, run its command, then fill in the file it creates.

| I want to add... | Start with |
|:---|:---|
| A solved problem | `python scripts/new_problem.py cf 1850 D --title "Balanced Round"` |
| A theory article | `python scripts/new_theory.py searching first-true --title "First true"` |
| A reusable snippet | `python scripts/new_library.py segment-tree --title "Segment tree"` |

Platforms: `cf`, `at`, `cses`. Theory categories: `searching`, `data-structures`, `graphs`, `dp`, `math`.

### A solved problem

Keep it short and honest. Record the insight that unlocked it, the approach, the complexity, the mistakes you made, and your code. If it used a technique from the notebook, link that theory article.

### A theory article

Write one technique per article: the idea, a clean implementation, the complexity, common pitfalls, and practice problems. Give it a unique name — solved problems that use it will be listed at the bottom automatically.

### A reusable snippet

Save code you would want to copy again, with a few words on when to use it and what can go wrong.

### Tags

Use the existing vocabulary. If a new tag is truly needed, add it to `scripts/tags.txt` so every entry stays searchable.

---

## Before you finish

```bash
make check
make serve
```

`make check` validates what you wrote. `make serve` lets you read it in the browser. `make build` checks the whole site; pushing to `main` publishes it.

> Keep theory clean. Let problem notes hold the messy parts.
