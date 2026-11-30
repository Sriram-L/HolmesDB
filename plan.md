# HolmesDB: Plan

> Working title. A personal competitive-programming knowledge base: a static docs site (in the style of cp-algorithms.com) with LaTeX-paper typography, rendered math, interactive code visualizers, per-problem logs, instant search, and tag-based querying.

Status: **building (M0-M7, M9, M11 done; M8 and M10/V8 pending)**. Last updated: 2026-11-29.

---

## 1. Goals and non-goals

### Goals

1. **Log every solved problem** with insight, approach, mistakes, complexity, and code, in a consistent format.
2. **Write theory articles** (segment tree, digit DP, ...) in the style of cp-algorithms: definition, idea, implementation, complexity, pitfalls, practice problems.
3. **Cross-link both ways.** Problem notes link to the theory they use, and theory pages automatically list the problems solved with them.
4. **Query easily.** Full-text search, tag pages, and filterable tables (by rating, platform, verdict, topic).
5. **Terminal-paper look.** Monospace structure, serif prose, a Catppuccin palette with one mauve accent, numbered theorem/lemma/proof boxes, and MathJax math.
6. **Interactive code visualizers.** Step through a fixed input with live variables, synced to the real solution code (spec: `visualizer.md`).
7. ~~Optional PDF export~~ **Dropped.** No PDF export is planned; the Pandoc template and `make pdf` are unused.
8. **Open source and plain files.** Everything is Markdown and version-controlled, so no lock-in.

### Non-goals (for now)

- A terminal-first logging CLI (a tiny scaffold script is fine, but it is not the primary interface).
- Hosting a judge, running code in the browser, or syncing with platform APIs.
- A multi-user or collaborative workflow.
- Perfect TeX-quality line breaking on the web.
- PDF export (dropped), and TikZ/LaTeX figure generation (replaced by the code visualizer).

---

## 2. Design principles

- **Plain Markdown is the source of truth.** Everything else is derived.
- **Nothing generated is committed by hand.** Indexes, practice lists, and tables are produced at build time from frontmatter.
- **Minimal and fast.** Static site, no database, no heavy runtime.
- **One page = one idea.** Short problem notes, carefully written theory pages.
- **Keep messy and clean content apart.** Personal mistakes go in problem notes, and theory pages stay clean.

---

## 3. Stack

| Concern | Choice | Why |
|---|---|---|
| Site generator | **Zensical** (classic variant), reading `mkdocs.yml` | Maintained successor to Material for MkDocs from the same team; keeps the Material look and CSS; built-in search, tags, nav tabs |
| Math | **MathJax 3** via `pymdownx.arithmatex` | Default TeX-style output stays visually compatible with the serif body text |
| Dynamic content | **Macros** (Zensical's support for `mkdocs-macros-plugin` functionality) | Jinja in Markdown, plus a `main.py` hook for practice lists and tables; confirm the hook runs in M11 |
| Diagrams (main) | **Code visualizer**: vanilla JS + CSS replaying precomputed JSON traces | Interactive, themed from the site tokens, no build dependency in the browser (`visualizer.md`) |
| Diagrams (quick) | **Mermaid** (built into the theme) | Flowcharts and state machines without writing a trace |
| Fonts | **JetBrains Mono (UI, headings, code) / Source Serif 4 (content)** web fonts, self-hosted | Monospace structure, comfortable serif reading, offline-safe |
| PDF export | *Not planned* | The Pandoc template exists but is unused |
| Deployment | **GitHub Pages** via GitHub Actions (or local `zensical serve` only) | Free, static |
| Editor | Any (VS Code / Neovim / etc.) | Plain files |

**Dependency note:** Material for MkDocs is in maintenance until 2027-05-05 (moved from 2026-11-05 in release 9.8.0), so the project moves to its successor, **Zensical** (M11). Zensical reads the existing `mkdocs.yml`, and its classic variant preserves the Material look, so the CSS-only styling carries over unchanged. Per Zensical's release notes, macros support arrived in 0.0.40 and a tags replacement in 0.0.58, and 0.1.0 was announced as closing the major compatibility gaps with MkDocs. Zensical is still pre-1.0 (the releases page lists 0.1.4 as latest; check PyPI for newer), so pin its version and keep the plugin configuration in `mkdocs.yml` for now: a GitHub issue reported macros not loading when configured through `zensical.toml` (status unchecked). Because the content is plain Markdown, the move is a config and tooling change, not a content rewrite.

---

## 4. Repository layout

```
holmesdb/
├── plan.md, styling.md, visualizer.md
├── mkdocs.yml
├── main.py                       # macros: tables, generated indexes, practice lists
├── requirements.txt
├── Makefile                      # check, traces, serve, build, fonts
├── traces/                       # visualizer trace generators (see visualizer.md)
│   ├── build.py                  # runs every generator, writes docs/**/viz/*.json
│   ├── viz.py                    # region loader, highlighter, Trace
│   ├── binary_search.py
│   └── src/binary_search.cpp
├── scripts/
│   ├── check_frontmatter.py      # validates problems, theory, library, and tags
│   ├── new_problem.py            # python scripts/new_problem.py cf 1850 D
│   ├── new_theory.py             # python scripts/new_theory.py searching first-true
│   ├── new_library.py            # python scripts/new_library.py segment-tree
│   └── tags.txt                  # controlled tag vocabulary
├── templates/
│   ├── problem.md
│   ├── theory.md
│   └── library.md
└── docs/
    ├── index.md
    ├── how-to.md                 # where to add each kind of entry
    ├── tags.md                   # generated tag page
    ├── theory/
    │   ├── index.md              # generated index by category
    │   ├── searching/
    │   │   ├── binary-search.md
    │   │   └── viz/binary-search.json
    │   ├── data-structures/.gitkeep
    │   ├── graphs/.gitkeep
    │   ├── dp/.gitkeep
    │   └── math/.gitkeep
    ├── problems/
    │   ├── index.md              # generated table
    │   ├── codeforces/
    │   ├── atcoder/.gitkeep
    │   └── cses/
    ├── library/                  # reusable snippets; index.md is generated
    ├── stylesheets/              # extra.css, px-theme.css, px-viz.css
    ├── javascripts/              # mathjax.js, tables.js, visualizer.js
    └── fonts/                    # self-hosted JetBrains Mono / Source Serif 4
    └── fonts/                    # self-hosted JetBrains Mono + Source Serif 4 .woff2
```

---

## 5. Content model

### 5.1 Two page types

**Theory page** (`docs/theory/**`): a careful, cp-algorithms-style article.

```markdown
---
tags: [searching]
slug: binary-search         # stable id used by problem notes
---

# Title

One-paragraph definition of what it solves.

## Idea
## Implementation
## Complexity
## Pitfalls
## Practice problems
{{ practice("binary-search") }}
```

**Problem note** (`docs/problems/**`): short, personal, structured.

```markdown
---
platform: Codeforces
problem_id: 1850D
title: Balanced Round
url: https://codeforces.com/problemset/problem/1850/D
rating: 1200
tags: [sorting, greedy]
theory: [binary-search]       # slugs of theory pages it uses
verdict: AC                   # AC | WA | TLE | HINT | UPSOLVED
solved_on: 2026-11-29
time_spent_min: 25
used_hint: false
---

# CF 1850D: Balanced Round

## Statement (short)
## Key insight
## Approach
## Complexity
## Mistakes
## Code
## Related
```

### 5.2 Frontmatter schema

| Field | Type | Required | Notes |
|---|---|---|---|
| `platform` | string | yes | Codeforces, AtCoder, CSES, ... |
| `problem_id` | string | yes | e.g. `1850D`, `abc300_e` |
| `title` | string | yes | |
| `url` | string | recommended | |
| `rating` | int | optional | Platform rating if known |
| `tags` | list | yes | Controlled vocabulary (see 5.3) |
| `theory` | list | recommended | Theory slugs; drives the "practice problems" lists |
| `verdict` | enum | yes | AC / WA / TLE / HINT / UPSOLVED |
| `solved_on` | date | yes | ISO format |
| `time_spent_min` | int | optional | For stats |
| `used_hint` | bool | optional | Honest progress tracking |

### 5.3 Tag vocabulary

Keep a short controlled list in `docs/tags-vocabulary.md` (or `scripts/tags.txt`) and have `check_frontmatter.py` reject unknown tags. This keeps the tag pages clean. Starter set: `binary-search`, `sorting`, `greedy`, `dp`, `graphs`, `trees`, `dsu`, `segment-tree`, `math`, `number-theory`, `combinatorics`, `strings`, `geometry`, `constructive`, `implementation`.

### 5.4 Writing conventions

- Math: `$...$` inline and `$$...$$` display.
- Use admonitions for structure: **Insight**, **Pitfall**, **Lemma**, **Claim**, **Proof**, **Remark**.
- Code: fenced blocks with language, using the copy button. Reusable templates live in `docs/library/`, while problem-specific code lives in problem notes.
- Every theory page ends with practice problems, and every problem note links to at least one theory page where applicable.

---

## 6. Visual design (LaTeX-paper look)

### 6.1 Typography

- Self-host Source Serif 4 variable (`SourceSerif4Variable-Roman/Italic.woff2`, math handled by MathJax) in `docs/fonts/`.
- Self-host JetBrains Mono variable (`JetBrainsMono-Variable.woff2`, weights 100-800) for UI chrome, headings, and code; keep `theme.font: false` so Google Fonts are not loaded.
- `extra.css` retains the layout, spacing, math, theorem counters, and problem-table rules; the Catppuccin palette and font wiring live in `stylesheets/px-theme.css`, loaded last.
- `.md-typeset` uses Source Serif 4, left-aligned (`text-align: left; hyphens: manual`) with `text-wrap: pretty; font-optical-sizing: auto;`.
- 17px body, line-height 1.55, and a content column of about 720px; headings and code use JetBrains Mono with ligatures off.

### 6.2 Theorem-style boxes

Custom admonition types defined through `pymdownx.blocks`/`admonition` CSS: `theorem`, `lemma`, `claim`, `insight`, `pitfall`, `proof`, `remark`.

- Numbering via CSS counters (restart per page, for example "Lemma 1", "Lemma 2"). Cross-page numbering is out of scope for v1.
- `proof` ends with a right-aligned ∎.
- Flat hairline boxes with a 3px colored left border: mauve for theorem/lemma/claim, blue for insight, orange for pitfall, muted for proof/remark, green for example, red for WA.
- Titles are uppercase mono in the box color; no heavy colored banners. Full palette: `styling.md` §3.

### 6.3 Layout

- Narrow centered column, optional hidden right-hand TOC.
- Navigation tabs: **Theory | Problems | Library**.
- Light theme as default (cream or white), with a readable dark mode.

### 6.4 Optional later: Tufte-style sidenotes

Margin notes for asides and "why this works" comments, via footnotes plus custom CSS.

---

## 7. Diagrams: code visualizer

Diagrams are interactive step-throughs of a fixed input, not pre-rendered images. The full specification is in **`visualizer.md`**; the summary:

- A Python generator in `traces/` mirrors the C++ solution on the fixed input and writes a JSON trace (one frame per executed line) into `docs/**/viz/`.
- A small vanilla JS widget (`javascripts/visualizer.js`) plays the trace: highlighted code lines, a variables panel, an array (later grid) view, and prev/next/play/scrub controls.
- Styling lives in `stylesheets/px-viz.css` and uses only the `--px-*` tokens from `px-theme.css`, so light and dark mode work with no extra work.
- Embedding is one Markdown line: `[Binary search trace](viz/binary-search.json){ .px-viz }`.

**TikZ and LaTeX figure generation are removed.** Delete `templates/standalone-figure.tex`, `scripts/build_figures.sh`, the `make figures` target, every `figures/` folder with its `.tex`/`.svg`/`.pdf` files, the TikZ steps in CI, and `javascripts/figures.js` plus the figure rules in `px-theme.css` (they existed only for TikZ images; keep them only if you add other images later).

### 7.1 Quick diagrams

Mermaid via `pymdownx.superfences` for flowcharts, state machines, and simple graphs where writing a trace is not worth it.

---

## 8. Automation

All derived content is produced at build time via `main.py` (macros plugin), so no generated files need committing.

| Feature | Mechanism |
|---|---|
| `{{ practice("slug") }}` | Scans `docs/problems/**` frontmatter for `theory` containing `slug`, and renders a table (problem, rating, verdict, link) |
| Problems index | `docs/problems/index.md` renders a sortable table of all problems; filtering by rating, platform, and verdict via a small JS table-sorter or plain columns |
| Stats page (later) | Counts by tag, rating bucket, and month; streaks |
| Frontmatter validation | `scripts/check_frontmatter.py` in pre-commit or CI |
| Scaffolding | `scripts/new_problem.py cf 1850 D` creates a file from `templates/problem.md` with the date filled in |
| Visualizer traces | `make traces` runs `traces/build.py`, which writes `docs/**/viz/*.json`; CI re-runs it and fails on `git diff` (`visualizer.md` section 8) |

---

## 9. Draft `mkdocs.yml`

```yaml
site_name: HolmesDB
site_description: Competitive programming notes
docs_dir: docs

theme:
  name: material
  variant: classic                 # Zensical: keeps the Material look that px-theme.css builds on
  font: false                      # self-hosted JetBrains Mono / Source Serif 4 instead
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.top
    - navigation.indexes
    - toc.follow
    - search.suggest
    - search.highlight
    - content.code.copy
  palette:
    - scheme: default
      toggle: { icon: material/weather-night, name: Dark mode }
    - scheme: slate
      toggle: { icon: material/weather-sunny, name: Light mode }

plugins:
  - search
  - tags:
      tags_file: tags.md
  - macros:
      module_name: main

markdown_extensions:
  - admonition
  - pymdownx.details
  - pymdownx.arithmatex:
      generic: true
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - pymdownx.snippets:
      base_path: ["."]            # lets pages include traces/src/*.cpp
      check_paths: true
  - pymdownx.tabbed:
      alternate_style: true
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
  - footnotes
  - attr_list
  - md_in_html
  - toc:
      permalink: true

extra_css:
  - stylesheets/extra.css
  - stylesheets/px-theme.css
  - stylesheets/px-viz.css          # visualizer, loaded last

extra_javascript:
  - javascripts/mathjax.js
  - javascripts/visualizer.js
  - https://unpkg.com/mathjax@3/es5/tex-mml-chtml.js
```

`docs/javascripts/mathjax.js` (standard Material setup):

```javascript
window.MathJax = {
  tex: {
    inlineMath: [["\\(", "\\)"]],
    displayMath: [["\\[", "\\]"]],
    processEscapes: true,
    processEnvironments: true
  },
  options: { ignoreHtmlClass: ".*|", processHtmlClass: "arithmatex" }
};
document$.subscribe(() => {
  MathJax.startup.output.clearCache();
  MathJax.typeset();
});
```

`requirements.txt`: `zensical==0.1.4` (pinned; bundles `pymdown-extensions`), plus pinned `pygments`, `pyyaml`, and `python-frontmatter` for the local scripts. The `mkdocs-material` and `mkdocs-macros-plugin` rollback packages were dropped after M11 passed; `mkdocs.yml` remains the config file.

---

## 10. Querying and search

- **Full-text:** built-in search (title, headings, body), with suggestions.
- **By tag:** the tags plugin generates a `tags.md` index with every page under each tag.
- **By numeric fields** (rating, time, date): the generated problems table and (later) the stats page. The tags plugin cannot filter numerically.
- **Shell fallback:** `rg -l "rating: 1[5-9]" docs/problems` or similar, and `rg` over frontmatter for ad hoc questions.

---

## 11. PDF export

**Not planned.** The Pandoc template, Lua filter, and `make pdf` target were removed. Nothing in the visualizer depends on them.

---

## 12. Deployment

- **Local:** `zensical serve` for live preview.
- **Publish:** GitHub Actions workflow that installs requirements, runs `scripts/check_frontmatter.py`, checks that traces are up to date (`python traces/build.py --check`), runs `zensical build --strict`, and deploys to GitHub Pages.
- **Privacy:** decide whether the repo and site are public. Personal mistake logs may be better private.

---

## 13. Daily workflow

See `docs/how-to.md` for the folder/command table. In short:

1. Solve a problem; scaffold with `python scripts/new_problem.py cf 1850 D`.
2. Fill in insight, approach, mistakes, and code, and set the `theory:` and `tags:` fields.
3. Add theory with `python scripts/new_theory.py <category> <slug>` and code with `python scripts/new_library.py <name>`.
4. If a step-through helps, add a trace under `traces/` and run `make traces`.
5. `make check && make build`, then `make serve` to review. Commit.
6. Weekly: refine one theory page, using the problems solved that week as material.

---

## 14. Milestones

- [x] **M0: Skeleton.** Repo, `mkdocs.yml`, requirements, nav tabs, `index.md`; `mkdocs build --strict` works.
- [x] **M1: Math and code.** MathJax configured, code copy buttons, syntax highlighting; verified with `docs/theory/searching/binary-search.md`.
- [x] **M2: Paper look.** Self-hosted Source Serif 4 content font with Inter UI, justified text, theorem/lemma/proof/insight/pitfall boxes with CSS counters.
- [x] **M3: Content model.** Problem and theory templates, frontmatter schema, tag vocabulary, `check_frontmatter.py`, scaffold script.
- [x] **M4: Diagrams.** *(Superseded by M10.)* A TikZ pipeline was built, then removed in favor of the code visualizer.
- [x] **M5: Automation.** `practice()` macro, filterable/sortable problems index, tags page, and five sample problem notes.
- [x] **M6: PDF export.** *(Dropped; the Pandoc template is unused.)*
- [x] **M7: Deploy.** GitHub Actions workflow added; enable after the public/private decision.
- [ ] **M8: Polish.** Stats page, sidenotes (optional), cross-page theorem numbering (optional).
- [x] **M9: Terminal-paper styling.** Fonts, Catppuccin palette, flat chrome, mono headings without rendered hashes, and verdict pills are applied. Manual visual QA (`styling.md` §12) remains optional.
- [ ] **M10: Code visualizer.** TikZ pipeline removed; V0-V7 done (trace pipeline, widget, and theme). V8 (second visualizer) is still pending (`visualizer.md`).
- [x] **M11: Move to Zensical.** Built and served with pinned `zensical==0.1.4` from a fresh virtualenv using the existing `mkdocs.yml` and `theme: variant: classic`. Verified macros (including the `main.py` relative-link fallback to `env.page.path`), the tags page, `search.json`, the `viz/*.json` embed, MathJax, `document$` in the JS bundle, and CSS/JS loading. CI, `Makefile`, and requirements now use Zensical; `mkdocs.yml` was kept instead of converting to `zensical.toml`.

---

## 15. Risks and open questions

### Risks

| Risk | Mitigation |
|---|---|
| Material for MkDocs reaches end of life on 2027-05-05 | Move to Zensical (M11), well before that date; CSS-only styling carries over with the classic variant |
| Zensical is pre-1.0 (0.1.x), so plugin or config gaps may remain | Pin the version; keep plugin config in `mkdocs.yml`; verify the `main.py` macros hook, tags, snippets, and `document$` in M11; keep the Material setup as a rollback until M11 passes; fallback for macros is a pre-build script that writes the generated Markdown |
| MathJax font differs slightly from the self-hosted body font | Keep Source Serif 4 body and MathJax's TeX-style output visually compatible; test early (M1/M2) |
| Admonition numbering restarts per page | Accept for v1; later, a macro-based counter if needed |
| Visualizer trace drifts from the C++ shown on the page | Generator addresses lines by text, not number, and the build compiles and runs the C++ and compares its answer (`visualizer.md` section 8) |
| Notes feel like a chore and get dropped | Keep the problem template short; allow "stub" notes (verdict, one-line insight) |
| Mistake logs are personal | Decide public vs private before publishing |

### Open questions

1. Public or private site and repo? **Still open; controls whether the deploy workflow is enabled.**
2. Commit generated SVGs, or build figures in CI? **Moot: TikZ removed. Generated trace JSON is committed and CI only verifies it (`visualizer.md`).**
3. Light default or dark default theme? **Resolved: light default with a dark toggle.**
4. Which platforms to cover first (Codeforces, AtCoder, CSES)? **Started with Codeforces and CSES; AtCoder folder is scaffolded.**
5. Do you want cross-page theorem numbering, or is per-page enough? **Resolved for v1: per-page CSS counters.**
6. Should the code library (`docs/library/`) be part of the site, or a separate repo? **Resolved for v1: part of the site.**

---

## 16. Immediate next steps

1. Decide public/private and enable the deploy workflow.
2. Do V8: add a second visualizer (DP table or two pointers) using `visualizer.md` section 7.
3. Optional: implement M8 (stats page, sidenotes, cross-page theorem numbering).
4. Optional: convert `mkdocs.yml` to `zensical.toml` and re-verify macros.
