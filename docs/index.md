---
title: Home
---

# HolmesDB

A personal knowledge base for competitive programming: short problem logs, careful theory articles, and a searchable index of everything solved.

The site is built from plain Markdown. Derived content—practice lists, the problem table, and tag pages—is generated at build time from frontmatter.

## Start here

- [Binary search](theory/searching/binary-search.md) — the first theory article, with worked trace and correctness proof.
- [Problem log](problems/index.md) — filterable table of solved problems.
- [Library](library/index.md) — reusable code templates.
- [Tags](tags.md) — browse by topic.
- [Adding content](how-to.md) — where to put a new problem, theory article, or library snippet.

## What a note looks like

Every problem note records the insight, approach, complexity, mistakes, and code. Theory pages stay clean; the messy parts live in the problem notes and link back to the theory they used.

A monotone predicate $P$ over a half-open range $[lo, hi)$ is the binary-search pattern:

$$
P(i) = \text{true} \;\Rightarrow\; P(j) = \text{true} \quad \text{for all } j \ge i.
$$
