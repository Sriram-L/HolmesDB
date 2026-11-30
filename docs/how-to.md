---
title: Adding content
---

# Adding content

Use the standard folder for each kind of entry. The folder, not the filename, decides what the entry is.

| To add | Folder | Scaffold command |
|:---|:---|:---|
| Solved problem | `docs/problems/<platform>/` | `python scripts/new_problem.py cf 1850 D --title "Balanced Round"` |
| Theory article | `docs/theory/<category>/` | `python scripts/new_theory.py searching first-true --title "First true"` |
| Reusable code | `docs/library/` | `python scripts/new_library.py segment-tree --title "Segment tree"` |
| Visualizer trace | `traces/` and `traces/src/` | Copy `binary_search.py` / `binary_search.cpp`, then `make traces` |
| Tag | `scripts/tags.txt` | Add one line, then `make check` |

Problem platforms are `codeforces`, `atcoder`, and `cses`. Theory categories are `searching`, `data-structures`, `graphs`, `dp`, and `math`; empty categories keep a `.gitkeep` so they are not lost.

## After adding a file

1. Fill in the template. Keep `slug` in theory pages unique; problem notes link to it with `theory: [slug]`.
2. Run `make check` to validate frontmatter and tags.
3. Run `make traces` if you added a visualizer, then `make build`.
4. Run `make serve` to review it in the browser.

The problem table, theory index, library index, tag pages, and practice lists are generated from frontmatter, so a new page appears in those lists as soon as the file is in the right folder. Add a line to `nav` in `mkdocs.yml` only if you also want the page in the sidebar.
