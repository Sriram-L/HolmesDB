---
title: Problems
---

# Problem log

Every solved problem is logged in one place. Sort by clicking a column header; filter by platform, verdict, rating bucket, or free text.

{{ problems_table() }}

## Adding a note

Copy `templates/problem.md` into the right platform folder, or scaffold one:

```bash
python scripts/new_problem.py cf 1850 D --title "Balanced Round"
```

Fill in the insight, mistakes, and code, then set `tags` and `theory` in frontmatter. The table above and every theory page's practice list update at build time.
