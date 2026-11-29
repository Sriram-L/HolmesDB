# Project X: Visualizer Plan

> Interactive, theme-matched step-throughs of an algorithm on one fixed input, synced to the real solution code. Replaces the TikZ/LaTeX figure pipeline.

Status: **proposal**. Last updated: 2026-11-29.

What I tested: the Python side of the pipeline (trace generator, C++ verification, the staleness check, the snippet include, and the Markdown embed). That code is in Appendix A and ran as written. What I did **not** test: the browser widget (JS and CSS). Those sections are a specification and a reference CSS to build from, not finished code.

---

## 0. The decision in one table

| Topic | Decision |
|---|---|
| What it is | A step-through of **one algorithm on one fixed input**: highlighted code, live variables, and a visual of the data, with prev/next/play/scrub |
| How it runs | **Replays a precomputed JSON trace.** No code runs in the browser |
| Where traces come from | A small **Python generator mirrors the C++** on the fixed input. The build compiles and runs the C++ and fails if its answer disagrees |
| Code shown | The **same C++ file** is traced, highlighted at build time with Pygments, and (optionally) included on the page through `pymdownx.snippets` |
| Frontend | Vanilla JS and CSS, inline SVG for the data view. **No libraries, no new runtime dependencies** |
| Theming | **Only `--px-*` tokens** from `px-theme.css`. Light and dark follow automatically. No white cards, no hard-coded colors |
| Embedding | One Markdown line: `[Binary search trace](viz/binary-search.json){ .px-viz }` |
| Removes | The whole TikZ/LaTeX figure pipeline (section 2) |
| First target | Binary search, `lower_bound(5)` on `[1, 3, 3, 5, 8, 9, 12]`: 15 frames, about 5.7 KB of JSON (measured) |

Why this shape:

1. **Fixed input means no execution in the browser.** Everything is computed once at build time, so the page only needs a tiny player, and it works offline and on any static host.
2. **The code on screen is the code that was traced.** One C++ file feeds the trace, the highlighting, and the page. The view cannot drift from the code.
3. **It inherits the site's look for free.** The widget reads the same CSS variables as everything else, so a future palette change restyles it too.
4. **No build dependency in the browser or CI beyond Python.** TeX, poppler, and `pdftocairo` are no longer needed.

---

## 1. Scope

### In v1

- One **array view** (cells, indices, pointers such as `lo`, `hi`, `mid`, live/dead range, probed cells, answer cells).
- Code panel with the current line highlighted, a variables panel with changed values flagged, and a one-line explanation per step.
- Controls: reset, prev, next, play/pause, scrub slider, speed. Keyboard support.
- Several visualizers per page; works with Material's instant navigation.

### Later (v1.1 and beyond)

- A **grid view** for DP tables (cell roles per frame, arrows for transitions).
- Optional **"key steps only"** toggle, using a `key` flag on frames.
- **Math in notes** by calling MathJax on the note element after each render.
- Graph and tree views (BFS/DFS, segment tree), if two or three pages need them.

### Out of scope

- User-editable input, or running code in the browser (Pyodide, WebAssembly).
- Printing or PDF fallback (PDF export is dropped).
- Deep links to a specific step (kept out so the URL hash stays free for headings).
- Tracing real C++ with a debugger. See section 14 for why, and when it would become worth it.

---

## 2. Remove the TikZ pipeline first (milestone V0)

Do this before building anything, so `mkdocs build --strict` flags any dangling reference.

| Item | Action |
|---|---|
| `docs/theory/searching/figures/binary-search-trace.{tex,svg,pdf}` | Delete |
| Every `figures/` folder under `docs/theory/` and `docs/problems/` | Delete (they only held TikZ output) |
| `templates/standalone-figure.tex` | Delete |
| `scripts/build_figures.sh` | Delete |
| `Makefile` | Remove the `figures` target (and `pdf` if you also drop PDF export) |
| CI workflow | Remove any step that installs TeX or poppler, or builds figures |
| `docs/javascripts/figures.js` and the figure rules in `px-theme.css` (white card, centering, overlay) | Delete. They existed only for TikZ images. Keep them only if you plan to embed other images |
| `docs/theory/searching/binary-search.md` | Remove the `![...](figures/binary-search-trace.svg)` line and its sentence |
| `plan.md` and `styling.md` | Apply the edits in section 15 |

Optional and related: with PDF export dropped, `templates/pandoc/` and the `make pdf` target are dead code. I left them alone because you only asked about TikZ, but they are safe to delete.

Verify:

```bash
grep -rniE "tikz|latexmk|pdftocairo|build_figures|figures/" --exclude-dir=.git .
mkdocs build --strict
```

The grep should show only historical mentions (for example, a note in a changelog), and the build should pass with no link warnings.

I already applied this to the sample files I produced: the TikZ files are deleted, the sample `binary-search.md` no longer references the figure, and `plan.md` and `styling.md` are updated (section 15).

---

## 3. Experience spec

### 3.1 Layout

```
+---------------------------------------------------------------+
| lower_bound(5) on a                               step 4 / 15 |
+------------------------------+--------------------------------+
|  1  int lower_bound_idx(...) |      1   3   3   5   8   9  12 |
|  2    int lo = 0, hi = ...   |     [ ] [ ] [ ] [ ] [ ] [ ] [ ]|
|  3    while (lo < hi) {      |      0   1   2   3   4   5   6 |
| >4      int mid = ...        |      |lo                  hi|   |
|  5      if (a[mid] >= x) {   |                  ^ mid         |
|  ...                         |   lo 0     hi 7     mid 3      |
|                              |   probe the middle: mid = 3    |
+------------------------------+--------------------------------+
| reset   prev   next   play    ------o-----------   speed 1x   |
+---------------------------------------------------------------+
```

- **Header:** title (mono) on the left, step counter on the right, both muted.
- **Left:** the code panel, with line numbers. The current line has a tinted background and a 2px accent bar on the left.
- **Right:** the data view on top, the variables panel below it, then one explanatory sentence in the serif voice.
- **Bottom bar:** the controls.
- **Narrow containers (under about 560px):** the two columns stack (code above, view below). Wide code scrolls horizontally inside its panel and never wraps.

### 3.2 Controls and keys

| Control | Mouse | Keyboard (when focus is inside the widget) |
|---|---|---|
| prev / next | Buttons | Left / Right arrow |
| First / last frame | reset button, slider | Home / End |
| Play / pause | Button | Space |
| Scrub | Slider | Arrow keys when the slider is focused |
| Speed | Select: 0.5x, 1x, 2x | none |

Keys only act while focus is inside the widget, so they never hijack Material's own shortcuts or normal page scrolling. The widget root is focusable (`tabindex="0"`) with a visible focus ring.

### 3.3 Behavior

- Every frame is a complete snapshot, so scrubbing is random access.
- Variables not yet assigned show a muted dash. The panel's variable order is fixed up front, so nothing jumps around between steps.
- A variable that changed since the previous frame gets an accent border and a light accent tint, which fades after about 600 ms.
- Autoplay advances every 900 ms divided by the speed, stops on the last frame, and restarts from the beginning if you press play at the end.
- The final frame shows the answer cell in green and the explanation sentence.
- Under `prefers-reduced-motion`, all transitions and fades are disabled. Autoplay still works, because the user asked for it.

### 3.4 Accessibility

- The root is `role="group"` with an `aria-label` of the form "Visualizer: <title>".
- Controls are real `<button>` elements; the slider is a real `<input type="range">` with `aria-valuetext` such as "step 4 of 15: probe the middle: mid = 3".
- The explanation sentence is an `aria-live="polite"` region.
- The visual is not the only carrier of meaning: the variables panel and the note repeat every state change in text.
- If the trace fails to load, the card shows a one-line error and the original link stays clickable. Without JavaScript, the page simply shows the link text (write meaningful link text, for example "Binary search trace (needs JavaScript)").

---

## 4. Theming: matching the existing UI

### 4.1 Rule

`px-viz.css` contains **no color literals**. Every color, font, and radius comes from the tokens defined in `px-theme.css` (see `styling.md` section 6). That is what makes the widget follow light mode, dark mode, and any future palette change.

The sketch assumes your `px-theme.css` still defines these tokens. Check the names there before copying: `--px-bg`, `--px-bg-code`, `--px-fg`, `--px-muted`, `--px-rule`, `--px-accent`, `--px-blue`, `--px-green`, `--px-red`, `--px-orange`, `--px-serif`, `--px-mono`, `--px-radius`.

### 4.2 Token map

| Element | Token |
|---|---|
| Card border, dividers | `--px-rule`, corner radius `--px-radius` |
| Card, data view, controls background | `--px-bg` |
| Code panel background | `--px-bg-code` |
| Code token colors | **Not set here.** Pygments classes sit inside a `.highlight` wrapper, so Material's existing rules and your `--md-code-hl-*` variables color them exactly like every other code block |
| Current line | Background `color-mix(in srgb, var(--px-accent) 14%, transparent)` (the same value as `--md-code-hl-color`) plus a 2px `--px-accent` bar |
| Line numbers, step counter, index labels | `--px-muted` |
| Titles, labels, buttons, variables | `--px-mono` |
| Explanation sentence | `--px-serif`, the prose voice |
| Live cell | Transparent fill, `--px-muted` outline |
| Dead cell | `--px-bg-code` fill, `--px-rule` outline, `--px-muted` text |
| Probed cell | 2px `--px-blue` outline |
| Answer cell | 2px `--px-green` outline and green text |
| Pointer colors | Named in the trace: `accent` (mauve), `blue`, `green`, `orange`, `muted` |
| Changed variable | `--px-accent` border and tinted fill |
| Buttons | 1px `--px-rule` outline, `--px-accent` on hover and focus |
| Slider | `accent-color: var(--px-accent)` |

Do not use red for pointers or probes. In the rest of the site red means WA.

### 4.3 Semantic colors are the same as before

| Meaning | Token |
|---|---|
| Range boundaries (`lo`, `hi`) | accent (mauve) |
| The probe (`mid`) | blue |
| The answer | green |
| Discarded cells | muted on code background |

This keeps the meaning the old TikZ figure used (boundaries, probe, answer), but in the site palette.

### 4.4 Contrast (measured)

Ratios use the WCAG formula and the hex values from `styling.md`. Target: at least 4.5:1 for text.

| Role | On page background (light / dark) | On code background (light / dark) |
|---|---|---|
| Text | 7.73 / 11.34 | 7.00 / 12.14 |
| Muted | 6.05 / 7.37 | 5.48 / 7.89 |
| Accent (mauve) | 5.24 / 8.07 | 4.75 / 8.64 |
| Blue | 4.75 / 7.79 | **4.31** / 8.34 |
| Green | 5.30 / 11.03 | 4.80 / 11.81 |
| Orange | 5.09 / 9.27 | 4.61 / 9.92 |

Two consequences:

1. **Keep colored text on the page background, not on the code background.** Blue on the light code background is 4.31:1, just under the target, so the data view and variables panel use `--px-bg`, and only the code panel uses `--px-bg-code`.
2. Code tokens were verified against the code background earlier. The accent tint on the active line slightly lowers that contrast, so check it in QA (section 13).

### 4.5 Reference CSS

Save as `docs/stylesheets/px-viz.css` and list it **after** `px-theme.css`. Untested; tune sizes by eye.

```css
/* ============================================================
   px-viz.css: code visualizer. No color literals; tokens only.
   ============================================================ */

/* shown only until the script mounts the widget */
a.px-viz { font-family: var(--px-mono); font-size: 0.85em; }

div.px-viz {
  container-type: inline-size;
  margin: 1.5rem 0;
  border: 1px solid var(--px-rule);
  border-radius: var(--px-radius);
  background: var(--px-bg);
  color: var(--px-fg);
  font-family: var(--px-mono);
  font-size: 0.72rem;
  text-align: left;
}
div.px-viz:focus-visible { outline: 2px solid var(--px-accent); outline-offset: 2px; }

/* ---------- header and control bar ---------- */
.px-viz__head,
.px-viz__bar { display: flex; align-items: center; gap: 0.75rem; padding: 0.45rem 0.8rem; }
.px-viz__head { justify-content: space-between; color: var(--px-muted); border-bottom: 1px solid var(--px-rule); }
.px-viz__bar  { flex-wrap: wrap; border-top: 1px solid var(--px-rule); }

/* ---------- body: code | view ---------- */
.px-viz__body { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); }
@container (max-width: 560px) {
  .px-viz__body { grid-template-columns: minmax(0, 1fr); }
  .md-typeset .px-viz .highlight { border-right: 0; border-bottom: 1px solid var(--px-rule); }
}

/* ---------- code panel (token colors come from the existing .highlight rules) ---------- */
.md-typeset .px-viz .highlight {
  margin: 0; border: 0; border-radius: 0;
  border-right: 1px solid var(--px-rule);
  background: var(--px-bg-code);
  overflow-x: auto;
}
.px-viz__code pre  { margin: 0; padding: 0.4rem 0; background: transparent; }
.px-viz__code code { display: block; padding: 0; background: transparent; font-size: 0.82em; line-height: 1.6; }
.px-viz__line { display: grid; grid-template-columns: 2.6em 1fr; white-space: pre; border-left: 2px solid transparent; }
.px-viz__ln   { padding-right: 0.8em; text-align: right; color: var(--px-muted); user-select: none; }
.px-viz__line.is-active {
  background: color-mix(in srgb, var(--px-accent) 14%, transparent);
  border-left-color: var(--px-accent);
}

/* ---------- right side ---------- */
.px-viz__side { display: flex; flex-direction: column; gap: 0.9rem; padding: 0.8rem; min-width: 0; }
.px-viz__view { overflow-x: auto; }
.px-viz__view svg { display: block; }

.px-viz .cell rect { fill: transparent; stroke: var(--px-muted); stroke-width: 1; }
.px-viz .cell text { fill: var(--px-fg); font: 600 13px var(--px-mono); text-anchor: middle; dominant-baseline: central; }
.px-viz .cell.is-dead rect  { fill: var(--px-bg-code); stroke: var(--px-rule); }
.px-viz .cell.is-dead text  { fill: var(--px-muted); font-weight: 400; }
.px-viz .cell.is-probe rect { stroke: var(--px-blue); stroke-width: 2; }
.px-viz .cell.is-answer rect { stroke: var(--px-green); stroke-width: 2; }
.px-viz .cell.is-answer text { fill: var(--px-green); }
.px-viz .idx { fill: var(--px-muted); font: 400 11px var(--px-mono); text-anchor: middle; }

.px-viz .ptr line { stroke: currentColor; stroke-width: 2; }
.px-viz .ptr text { fill: currentColor; font: 600 11px var(--px-mono); }
.px-viz .ptr { transition: transform 0.18s ease; }
.px-viz .c-accent { color: var(--px-accent); }
.px-viz .c-blue   { color: var(--px-blue); }
.px-viz .c-green  { color: var(--px-green); }
.px-viz .c-orange { color: var(--px-orange); }
.px-viz .c-muted  { color: var(--px-muted); }

/* ---------- variables and note ---------- */
.px-viz__vars { display: grid; grid-template-columns: repeat(auto-fill, minmax(5.5rem, 1fr)); gap: 0.4rem; }
.px-viz__var {
  display: flex; justify-content: space-between; gap: 0.5rem;
  padding: 0.25rem 0.5rem;
  border: 1px solid var(--px-rule); border-radius: var(--px-radius);
  font-variant-numeric: tabular-nums;
  transition: background-color 0.6s ease, border-color 0.6s ease;
}
.px-viz__var b { color: var(--px-muted); font-weight: 500; }
.px-viz__var.is-changed {
  border-color: var(--px-accent);
  background: color-mix(in srgb, var(--px-accent) 14%, transparent);
  transition: none;
}
.px-viz__note { margin: 0; min-height: 2.9em; font-family: var(--px-serif); font-size: 1.2em; line-height: 1.45; }

/* ---------- controls ---------- */
.px-viz__btn {
  font: inherit; color: var(--px-fg); background: transparent; cursor: pointer;
  border: 1px solid var(--px-rule); border-radius: var(--px-radius); padding: 0.2rem 0.6rem;
}
.px-viz__btn:hover { border-color: var(--px-accent); color: var(--px-accent); }
.px-viz__btn:focus-visible { outline: 2px solid var(--px-accent); outline-offset: 2px; }
.px-viz__btn:disabled { color: var(--px-muted); cursor: default; border-color: var(--px-rule); }
.px-viz__range { flex: 1 1 8rem; accent-color: var(--px-accent); }
.px-viz__hint { color: var(--px-muted); }

@media (prefers-reduced-motion: reduce) {
  .px-viz * { transition: none !important; }
}
```

Notes on the CSS:

- The selector `.md-typeset .px-viz .highlight` matches the specificity of the `.md-typeset .highlight` rule in `px-theme.css`, and it loads later, so it removes the border and radius there to avoid a double frame inside the card.
- The `@container` rule needs a recent browser. Without support, the two columns simply stay side by side.
- Cell outlines use `--px-muted` (6.05:1 on the page in light mode), because the pale `--px-rule` would be too faint for outlines that carry meaning.

---

## 5. Data model: trace schema v1

One JSON file per visualization. Every frame is a **complete snapshot** (no deltas), so any frame can be shown on its own.

```jsonc
{
  "v": 1,                                   // schema version
  "title": "lower_bound(5) on a",
  "lang": "cpp",
  "code": [ "<span class=\"kt\">int</span> ...", "..." ],   // one Pygments HTML string per displayed line
  "view": { "kind": "array", "values": [1, 3, 3, 5, 8, 9, 12] },
  "pointers": {
    "lo":  { "color": "accent", "at": "boundary" },
    "hi":  { "color": "accent", "at": "boundary" },
    "mid": { "color": "blue",   "at": "cell" }
  },
  "frames": [ /* see below */ ]
}
```

### Frame fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| `line` | int | yes | 1-based line of `code` that is executing |
| `vars` | object | yes | Variable name to value, shown in the variables panel |
| `note` | string | recommended | One sentence, plain text (escaped by the widget) |
| `ptr` | object | optional | Pointer name to index. For `at: "boundary"`, the marker sits on the left edge of that cell (index `n` means the right edge of the last cell). For `at: "cell"`, the marker sits under that cell |
| `live` | `[lo, hi]` | optional | Half-open live range. Cells outside it are drawn as discarded |
| `probe` | int list | optional | Cells outlined in blue |
| `answer` | int list | optional | Cells outlined in green |
| `values` | list | optional | Replaces `view.values` for this frame (for algorithms that modify the array, such as sorting) |
| `key` | bool | optional | Marks an iteration-level frame, for the future "key steps only" toggle |

### Rules

- Frame granularity: one frame per **executed source line**, including loop conditions. Skip lines that change nothing visible (lone braces).
- Budget: at most about 300 frames and 100 KB per trace. For longer runs, record only meaningful lines or mark `key` frames.
- Pointer labels: when two boundary pointers coincide (`lo` = `hi`), the widget draws one line labeled `lo=hi`. When two cell pointers share a cell, their names are joined with a comma.
- A future `grid` view follows the same pattern: `view` describes the table, and each frame lists per-cell roles.

### Real excerpt (from the tested prototype)

```jsonc
{
  "v": 1,
  "title": "lower_bound(5) on a",
  "lang": "cpp",
  "view": {"kind": "array", "values": [1, 3, 3, 5, 8, 9, 12]},
  "pointers": {"lo": {"color": "accent", "at": "boundary"}, "hi": {"color": "accent", "at": "boundary"}, "mid": {"color": "blue", "at": "cell"}},
  "code": [
    "<span class=\"kt\">int</span><span class=\"w\"> </span><span class=\"nf\">lower_bound_idx</span>...",
    "<span class=\"w\">    </span><span class=\"kt\">int</span><span class=\"w\"> </span><span class=\"n\">lo</span> ...",
    // ... 12 lines in total
  ],
  "frames": [
    {"line": 2,  "vars": {"lo": 0, "hi": 7},          "note": "search the half-open range [0, 7)", "ptr": {"lo": 0, "hi": 7}, "live": [0, 7]},
    // ...
    {"line": 5,  "vars": {"lo": 0, "hi": 7, "mid": 3}, "note": "a[3] = 5 >= 5", "ptr": {"lo": 0, "hi": 7, "mid": 3}, "live": [0, 7], "probe": [3]},
    {"line": 6,  "vars": {"lo": 0, "hi": 3, "mid": 3}, "note": "answer is at 3 or to its left, so hi = 3", "ptr": {"lo": 0, "hi": 3, "mid": 3}, "live": [0, 3], "probe": [3]},
    // ... 15 frames in total
    {"line": 11, "vars": {"lo": 3, "hi": 3},          "note": "first index with a[i] >= 5 is 3", "ptr": {"lo": 3, "hi": 3}, "live": [3, 3], "answer": [3]}
  ]
}
```

---

## 6. Architecture and file layout

```
project-x/
├── Makefile                          # traces, check-traces, serve, build
├── mkdocs.yml                        # snippets base_path, px-viz.css, visualizer.js
├── traces/
│   ├── build.py                      # run all generators, verify against C++, write JSON (--check for CI)
│   ├── viz.py                        # helper: region loader, Pygments highlighter, Trace, C++ runner
│   ├── binary_search.py              # one generator per visualization
│   └── src/
│       └── binary_search.cpp         # canonical C++ with snippet markers; the harness is not shown
└── docs/
    ├── javascripts/visualizer.js     # the widget
    ├── stylesheets/px-viz.css        # the theme (tokens only)
    └── theory/searching/
        ├── binary-search.md
        └── viz/binary-search.json    # generated, committed
```

Data flow:

```
traces/src/x.cpp ---------------------------+--> verify: compile, run, compare answer
        |                                   |
        +--> load region (snippet markers)  |
                    |                       |
traces/x.py ---> Trace.frame(...) ----------+--> docs/.../viz/x.json --> visualizer.js --> widget
                    |
                    +--> Pygments highlights each line (build time)
```

The JSON is committed so `mkdocs serve` and a plain `mkdocs build` need nothing extra. CI only checks that it is up to date.

---

## 7. Authoring workflow

For each new visualization:

1. **Write the C++** in `traces/src/<name>.cpp`. Wrap the function you want to show in snippet markers, and add a small `main` (outside the markers) that runs it on the fixed input and prints the answer:

   ```cpp
   // --8<-- [start:viz]
   ...function to show...
   // --8<-- [end:viz]
   int main() { /* fixed input, print the answer */ }
   ```

   Only the marked region is displayed and traced.

2. **Write the generator** `traces/<name>.py`. It defines `SRC`, `OUT`, and `build()` returning `(trace, result)`. Mirror the control flow of the C++ and call `t.frame(...)` where a line executes. Address lines by a unique substring of their text, `t.line("int mid")`, never by number, so editing the C++ cannot silently shift the trace.

3. **Run** `make traces`. It writes the JSON and checks that the C++ prints the same answer as the generator.

4. **Embed** the visualizer on the page with one line, and optionally include the same C++ region with a snippet (section 9).

5. **Commit** the `.cpp`, the `.py`, and the `.json`.

Always run the commands from the repository root: the generators use root-relative paths.

---

## 8. Build pipeline and verification

### 8.1 What `build.py` does

- Imports every generator in `traces/` (except `build.py` and `viz.py`).
- Calls `build()`, then compiles and runs the C++ with `g++`. If the printed answer differs from the generator's result, it stops with a message. If `g++` is not installed, it skips this check and says so.
- Writes the JSON (or, with `--check`, compares instead of writing).

### 8.2 What `--check` compares

Frames, view, pointers, title, version, and the **plain text** of the code lines (HTML tags stripped). It deliberately ignores the exact Pygments markup, so upgrading Pygments does not make CI fail. With the highlighted HTML committed, a Pygments change would otherwise show up as a diff on every trace.

I tested this: a clean run prints `ok` and exits 0, and changing one note makes it print `STALE` and exit 1.

### 8.3 Commands

```make
traces:
	python traces/build.py

check-traces:
	python traces/build.py --check
```

CI step, before `mkdocs build`:

```yaml
- run: python traces/build.py --check
```

### 8.4 What the verification does and does not prove

It proves the generator and the C++ **agree on the final answer** for the fixed input. It does not prove they take the same path, so a wrong intermediate step in the generator could slip through. Mitigations: keep generators short, mirror the C++ line for line, and eyeball each trace once. If this ever bites, section 14 describes tracing the real binary.

### 8.5 Dependencies

Pygments (already installed with Material through `pymdown-extensions`; pin it in `requirements.txt` for stable output) and, optionally, `g++`. Material 9.8 requires Python 3.11 or newer.

---

## 9. Page integration and configuration

### 9.1 Embed syntax

```markdown
[Binary search trace (needs JavaScript)](viz/binary-search.json){ .px-viz }
```

This uses the `attr_list` extension you already enable, and I confirmed it renders as `<a class="px-viz" href="viz/binary-search.json">`. Why a link instead of a raw `<div data-trace="...">`:

- MkDocs **rewrites relative links** in Markdown, so `viz/binary-search.json` resolves correctly whether `use_directory_urls` is on or off. A raw HTML attribute is not rewritten and would break under directory URLs.
- `mkdocs build --strict` reports a missing trace file as a broken link.
- Without JavaScript the reader still sees a working link.

The script finds `a.px-viz`, fetches its `href`, and replaces the link (and its wrapping paragraph, if the link is the only content) with the widget.

### 9.2 Optional: show the same code on the page

````markdown
```cpp
--8<-- "traces/src/binary_search.cpp:viz"
```
````

Snippet sections (introduced in pymdown-extensions 9.7) let the start and end markers live inside comments and are not printed in the output. I tested that this include produces exactly the lines the generator traces. Use it when the traced function is also the page's main implementation, so the page text is searchable and has a copy button. If the page's main implementation is a different generic template, skip the include and let the widget be the only place the code appears.

### 9.3 `mkdocs.yml` changes

```yaml
markdown_extensions:
  - pymdownx.snippets:
      base_path: ["."]            # build from the repo root; or: !relative $config_dir
      check_paths: true

extra_css:
  - stylesheets/extra.css
  - stylesheets/px-theme.css
  - stylesheets/px-viz.css        # new, last

extra_javascript:
  - javascripts/mathjax.js
  - javascripts/visualizer.js     # new
```

The default snippet base path is the current working directory, so `["."]` only works if you always build from the repo root. The `!relative $config_dir` form anchors it to the folder containing `mkdocs.yml`. I have not verified it against your MkDocs version, so try it and fall back to `["."]`.

### 9.4 Static file handling

`docs/**/viz/*.json` is copied to the site as a static file. The search plugin ignores it. Nothing is added to the navigation.

---

## 10. Widget implementation outline

About 250 to 300 lines of vanilla JS, no dependencies. Untested outline.

### 10.1 Mounting

```javascript
function initAll() {
  document.querySelectorAll("a.px-viz:not([data-px-ready])").forEach(mount);
}
// document$ is Material's page-load observable (you already use it in mathjax.js);
// it fires on every instant navigation, so widgets re-mount without duplicates.
if (window.document$) document$.subscribe(initAll);
else document.addEventListener("DOMContentLoaded", initAll);
```

`mount(a)`: mark the link as handled, `fetch(a.href)`, check `data.v === 1`, build the DOM, replace the link, and render frame 0. On failure, keep the link and append a one-line error. Cache fetched traces by URL. Ignore a response if the link has been removed from the page in the meantime.

### 10.2 DOM structure

```html
<div class="px-viz" role="group" aria-label="Visualizer: lower_bound(5) on a" tabindex="0">
  <div class="px-viz__head"><span>lower_bound(5) on a</span><span class="px-viz__step">step 1 / 15</span></div>
  <div class="px-viz__body">
    <div class="highlight px-viz__code"><pre><code>
      <span class="px-viz__line"><span class="px-viz__ln">1</span><span>...Pygments HTML...</span></span>
      <!-- one span per line -->
    </code></pre></div>
    <div class="px-viz__side">
      <div class="px-viz__view"><svg>...</svg></div>
      <div class="px-viz__vars"><!-- one .px-viz__var per variable --></div>
      <p class="px-viz__note" aria-live="polite"></p>
    </div>
  </div>
  <div class="px-viz__bar"><!-- buttons, range, speed select, key hint --></div>
</div>
```

The wrapper must keep the class `highlight`. That is what makes the existing syntax-token colors apply.

### 10.3 State and rendering

State is one integer, the frame index. `render(i)`:

1. **Code:** move the `is-active` class to line `frames[i].line`. If the line is outside the visible part of the code panel, adjust that panel's own `scrollTop`. Do not use `scrollIntoView`, which would scroll the whole page.
2. **Variables:** the order of names is computed once from all frames. Show the current value, or a dash if unassigned, and add `is-changed` for values that differ from frame `i - 1`.
3. **Array view:** rebuild or update the SVG (below).
4. **Note, counter, slider, `aria-valuetext`, button disabled states.**

### 10.4 Array view (SVG)

- Fixed cell size of about 40 px. The SVG gets its natural width, and `.px-viz__view` scrolls horizontally for long arrays. Do not scale text down to fit.
- Rows from the top: boundary labels, cells, index numbers, cell-pointer arrows and labels.
- Boundary pointers (`lo`, `hi`) are vertical lines on cell edges, so the half-open interval is visible directly. Index `n` is the right edge of the last cell.
- Cell pointers (`mid`) are arrows under a cell.
- Cell classes (`is-dead`, `is-probe`, `is-answer`) come from `live`, `probe`, and `answer`. Pointer color classes (`c-accent`, `c-blue`, ...) come from the trace.
- If a pointer falls outside the horizontal viewport, scroll the view so it is visible.

### 10.5 Playback and keys

- Playback uses chained `setTimeout` (900 ms divided by speed), not `setInterval`, so changing speed takes effect on the next step. It stops at the last frame.
- A single `keydown` handler on the root handles Left, Right, Home, End, and Space (only when the event target is not the range input or a button that handles its own keys). It calls `preventDefault` only for the keys it acts on.

### 10.6 Safety

All text from the trace (`note`, variable names and values, `title`) is inserted with `textContent`. Only the `code` lines are inserted as HTML, and those are generated by your own build with Pygments, never from user input.

---

## 11. Walkthrough: binary search

**Source** (`traces/src/binary_search.cpp`, displayed region only):

```cpp
int lower_bound_idx(const vector<int>& a, int x) {
    int lo = 0, hi = a.size();        // search in [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] >= x) {
            hi = mid;                 // answer is at mid or to its left
        } else {
            lo = mid + 1;             // answer is strictly right of mid
        }
    }
    return lo;
}
```

**Trace** (15 frames):

| Frames | Lines | What happens |
|---|---|---|
| 0 | 2 | Initialize: `lo = 0`, `hi = 7` |
| 1 to 4 | 3, 4, 5, 6 | `0 < 7`; `mid = 3`; `a[3] = 5 >= 5`; `hi = 3` |
| 5 to 8 | 3, 4, 5, 8 | `0 < 3`; `mid = 1`; `a[1] = 3 < 5`; `lo = 2` |
| 9 to 12 | 3, 4, 5, 8 | `2 < 3`; `mid = 2`; `a[2] = 3 < 5`; `lo = 3` |
| 13 | 3 | `3 < 3` is false, so stop |
| 14 | 11 | `return lo`, answer index 3 |

**Page change** (in the "Worked example" section of `docs/theory/searching/binary-search.md`):

```markdown
Find `lower_bound` of $x = 5$ in $a = [1, 3, 3, 5, 8, 9, 12]$. Step through the code:

[Binary search trace (needs JavaScript)](viz/binary-search.json){ .px-viz }
```

The existing text table can stay as a no-JavaScript summary, or go if the widget is enough. That is one of the open questions below.

---

## 12. Milestones

- [ ] **V0: Remove TikZ.** Section 2, including a clean `mkdocs build --strict`.
- [ ] **V1: Trace pipeline.** Add `traces/` (Appendix A), the binary search C++ and generator, `make traces`, and commit the JSON. `--check` passes.
- [ ] **V2: Page integration.** Snippet config in `mkdocs.yml`, the embed link on the binary search page, strict build shows no warnings. (The link renders as a plain link until V3.)
- [ ] **V3: Widget core.** Fetch, DOM, code panel with line highlight, variables panel, note, controls, keyboard, playback.
- [ ] **V4: Array view.** SVG cells, boundary and cell pointers, live/dead/probe/answer roles.
- [ ] **V5: Theme.** `px-viz.css` from section 4.5, light and dark QA, contrast check, narrow layout.
- [ ] **V6: Binary search page.** Replace the placeholder comment with the real embed. Decide whether to keep the text table (open question 1).
- [ ] **V7: CI and docs.** `check-traces` step in the workflow, a short "adding a visualizer" note in the repo README, pin Pygments.
- [ ] **V8: Second visualizer.** Pick one that stresses the schema (a DP table, or two pointers). Decide whether a `grid` view is needed. Re-check instant navigation under Zensical's classic variant (`styling.md` S8).

---

## 13. QA checklist

Functional

- [ ] All 15 frames step correctly forward and back; slider and keys agree.
- [ ] Autoplay stops on the last frame; pressing play there restarts.
- [ ] Two visualizers on one page work independently.
- [ ] Navigating between pages (instant navigation) leaves no duplicate or dead widgets.
- [ ] A missing or bad trace shows the error line and keeps the link.

Visual

- [ ] Light and dark mode both look native (header, tabs, code blocks, and the widget share borders, radii, and fonts).
- [ ] Active-line tint keeps code tokens readable (at least 4.5:1) in both modes.
- [ ] The widget is correct at about 375 px: columns stack, code scrolls, nothing overflows the page.
- [ ] A 30-element array scrolls inside the view without shrinking its text.

Accessibility

- [ ] Tab order is sensible, every control has a visible focus ring, the root is focusable.
- [ ] A screen reader announces the note on each step.
- [ ] With reduced motion on, nothing animates.

Build and content

- [ ] `mkdocs build --strict` passes; `make check-traces` passes.
- [ ] No requests to other hosts; no console errors.
- [ ] The code in the widget is character-for-character the C++ region that was verified.

---

## 14. Risks, alternatives, and open questions

### Risks

| Risk | Mitigation |
|---|---|
| The generator drifts from the C++ | Lines addressed by text, answer verified against the compiled C++, short generators (section 8.4) |
| Pygments upgrade changes highlighted HTML | `--check` compares plain code text only; pin Pygments |
| Material class names differ from my references | The CSS is small and token-based; inspect in dev tools |
| Zensical classic variant changes `document$` or `.highlight` behavior | Check in V8; the widget uses only CSS variables and class selectors |
| A trace is too long or heavy | Budget of about 300 frames and 100 KB; use `key` frames |
| Writing a generator per page is a chore | Keep visualizers for key theory pages only; shared helpers in `viz.py`; start with the array view |
| Blue text on the light code background fails contrast | Colored text stays on `--px-bg` (section 4.4) |

### Alternatives considered

These are my own assessments.

| Option | Verdict |
|---|---|
| **Precomputed trace plus vanilla widget (chosen)** | Static, themed, offline, tiny; costs one generator per visualization |
| Python Tutor embeds | Hosted by a third party, not themeable, needs the network |
| Pyodide or WebAssembly | Runs real code in the page, but adds megabytes and slow starts for a fixed input |
| D3, Observable, or similar libraries | Powerful, but heavy for a minimal site and not step-through by default |
| Video or animation tools (Manim) | Good-looking, but not interactive and heavy to produce |
| Tracing the real binary with `gdb` or `lldb` | Truest to the code, but needs a debugger scripting layer and pretty-printers for `vector` and friends. Worth revisiting only if mirrored generators keep drifting |

### Open questions

1. On the binary search page, keep the text trace table next to the widget, or remove it?
2. Should the page's implementation section include the traced C++ with a snippet, or stay with the generic `first_true` template and let the widget hold the concrete code?
3. Frame granularity: one frame per executed line (15 for binary search) by default, or per iteration with a "step into" toggle?
4. Do you want math in the explanation sentences (MathJax on the note) in v1, or plain text only?
5. Default playback speed, and should the widget autoplay once when scrolled into view? (I would say no.)

---

## 15. Changes made to the other documents

Applied to the files in this folder:

- **`plan.md`** (based on your uploaded version; I only touched TikZ, PDF, and visualizer lines):
  - Intro, goals 6 and 7, and the non-goals: diagrams are now visualizers, PDF export is dropped.
  - Stack table: the "Diagrams (main)" row is the visualizer; PDF export is marked not planned.
  - Repository layout: removed `build_figures.sh`, `standalone-figure.tex`, and all `figures/` folders; added `traces/`, `visualizer.js`, `px-viz.css`, and the generated `viz/` JSON.
  - Section 7 is now "Diagrams: code visualizer" and lists the removals. Section 11 (PDF export) is reduced to "not planned".
  - `mkdocs.yml` draft: snippets options, `px-viz.css`, and `visualizer.js`.
  - Automation table, deployment step, daily workflow, milestones (M4 and M6 marked superseded or dropped, new M10), and the risks and open-questions tables.
- **`styling.md`**:
  - Section 1 corrected. I had quoted the earlier end-of-life date of November 5, 2026. Releases 9.8.0 and 9.8.1 moved it to May 5, 2027, which matches your plan.
  - TikZ references removed: the figures row in the component table, the figure CSS rule, section 8 (now "Diagrams"), milestone S6, and open question 5.
- **`docs/theory/searching/binary-search.md`**: the TikZ image and its sentence are gone, with an HTML comment marking where the embed goes in V6.

---

## Appendix A: reference pipeline code (tested)

All of this ran as written: the generator produced 15 frames and 5,685 bytes of JSON, the compiled C++ printed the same answer, `--check` detected a deliberately stale trace, and the snippet include matched the traced region exactly.

### `traces/src/binary_search.cpp`

```cpp
#include <bits/stdc++.h>
using namespace std;

// --8<-- [start:viz]
int lower_bound_idx(const vector<int>& a, int x) {
    int lo = 0, hi = a.size();        // search in [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] >= x) {
            hi = mid;                 // answer is at mid or to its left
        } else {
            lo = mid + 1;             // answer is strictly right of mid
        }
    }
    return lo;
}
// --8<-- [end:viz]

int main() {                          // test harness: not shown, not traced
    vector<int> a = {1, 3, 3, 5, 8, 9, 12};
    cout << lower_bound_idx(a, 5) << "\n";
}
```

### `traces/viz.py`

```python
"""Tiny helper for building visualizer traces (schema v1)."""
import json, re, subprocess, tempfile, os
from pygments import highlight
from pygments.lexers import CppLexer
from pygments.formatters import HtmlFormatter

_MARK = re.compile(r"--8<--\s*\[\s*(start|end)\s*:\s*([a-z][-_0-9a-z]*)\s*\]")

def load_region(path, name="viz"):
    """Return the lines between the snippet markers, exactly as `--8<-- "path:name"` includes them."""
    out, inside = [], False
    for raw in open(path, encoding="utf-8").read().split("\n"):
        m = _MARK.search(raw)
        if m and m.group(2) == name:
            inside = (m.group(1) == "start")
            continue
        if inside:
            out.append(raw)
    if not out:
        raise SystemExit(f"{path}: no region '{name}'")
    return out

class Trace:
    def __init__(self, src_path, title, view, pointers=None):
        self.src_path, self.title, self.view = src_path, title, view
        self.pointers = pointers or {}
        self.lines = load_region(src_path)
        self.frames = []

    def line(self, needle):
        """1-based line number of the single region line containing `needle`."""
        hits = [i + 1 for i, l in enumerate(self.lines) if needle in l]
        if len(hits) != 1:
            raise SystemExit(f"line({needle!r}) matched {len(hits)} lines; make it unique")
        return hits[0]

    def frame(self, line, vars, note="", **state):
        self.frames.append({"line": line, "vars": dict(vars), "note": note, **state})

    def _highlighted(self):
        html = highlight("\n".join(self.lines), CppLexer(), HtmlFormatter(nowrap=True))
        parts = html.rstrip("\n").split("\n")
        assert len(parts) == len(self.lines), (len(parts), len(self.lines))
        return parts

    def to_json(self):
        return {"v": 1, "title": self.title, "lang": "cpp",
                "code": self._highlighted(), "view": self.view,
                "pointers": self.pointers, "frames": self.frames}

    def write(self, out_path):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(self.to_json(), f, ensure_ascii=False, separators=(",", ":"))

def run_cpp(src_path):
    """Compile and run the C++ file; return stdout (None if no compiler)."""
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, "a.out")
        try:
            subprocess.run(["g++", "-O0", "-std=c++17", src_path, "-o", exe], check=True, capture_output=True)
        except FileNotFoundError:
            return None
        return subprocess.run([exe], check=True, capture_output=True, text=True).stdout.strip()
```

### `traces/binary_search.py`

```python
from viz import Trace

OUT = "docs/theory/searching/viz/binary-search.json"
SRC = "traces/src/binary_search.cpp"

def build():
    a, x = [1, 3, 3, 5, 8, 9, 12], 5
    t = Trace(SRC, f"lower_bound({x}) on a",
              view={"kind": "array", "values": a},
              pointers={"lo": {"color": "accent", "at": "boundary"},
                        "hi": {"color": "accent", "at": "boundary"},
                        "mid": {"color": "blue", "at": "cell"}})
    L = t.line
    lo, hi = 0, len(a)
    t.frame(L("int lo = 0"), dict(lo=lo, hi=hi),
            f"search the half-open range [{lo}, {hi})",
            ptr=dict(lo=lo, hi=hi), live=[lo, hi])
    while True:
        t.frame(L("while (lo < hi)"), dict(lo=lo, hi=hi),
                f"{lo} < {hi} is {str(lo < hi).lower()}" + ("" if lo < hi else ", so stop"),
                ptr=dict(lo=lo, hi=hi), live=[lo, hi])
        if lo >= hi:
            break
        mid = lo + (hi - lo) // 2
        t.frame(L("int mid"), dict(lo=lo, hi=hi, mid=mid), f"probe the middle: mid = {mid}",
                ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
        ok = a[mid] >= x
        t.frame(L("if (a[mid] >= x)"), dict(lo=lo, hi=hi, mid=mid),
                f"a[{mid}] = {a[mid]} {'>=' if ok else '<'} {x}",
                ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
        if ok:
            hi = mid
            t.frame(L("hi = mid"), dict(lo=lo, hi=hi, mid=mid), f"answer is at {mid} or to its left, so hi = {hi}",
                    ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
        else:
            lo = mid + 1
            t.frame(L("lo = mid + 1"), dict(lo=lo, hi=hi, mid=mid), f"answer is right of {mid}, so lo = {lo}",
                    ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
    t.frame(L("return lo"), dict(lo=lo, hi=hi), f"first index with a[i] >= {x} is {lo}",
            ptr=dict(lo=lo, hi=hi), live=[lo, hi], answer=[lo])
    return t, lo
```

### `traces/build.py`

```python
"""Run every trace generator, verify against the C++, write docs/**/viz/*.json.

    python traces/build.py            # write
    python traces/build.py --check    # CI: fail if committed JSON is stale
"""
import sys, json, re, html, importlib, pathlib, os
sys.path.insert(0, os.path.dirname(__file__))
from viz import run_cpp

def plain(code_lines):                      # compare code as text, not Pygments' HTML
    return [html.unescape(re.sub(r"<[^>]+>", "", l)) for l in code_lines]

def main(check=False):
    bad = 0
    for path in sorted(pathlib.Path(__file__).parent.glob("*.py")):
        if path.stem in ("build", "viz"):
            continue
        mod = importlib.import_module(path.stem)
        trace, result = mod.build()
        got = run_cpp(mod.SRC)              # None when g++ is missing
        if got is not None and got != str(result):
            sys.exit(f"{path.stem}: trace says {result}, C++ prints {got}")
        new = trace.to_json()
        out = pathlib.Path(mod.OUT)
        if check:
            old = json.loads(out.read_text()) if out.exists() else None
            same = old and all(old[k] == new[k] for k in ("v", "title", "view", "pointers", "frames")) \
                   and plain(old["code"]) == plain(new["code"])
            print(("ok     " if same else "STALE  ") + mod.OUT)
            bad += 0 if same else 1
        else:
            trace.write(mod.OUT)
            print(f"wrote  {mod.OUT}  ({len(trace.frames)} frames, C++ check: {'skipped' if got is None else 'ok'})")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main("--check" in sys.argv)
```

---

## References

- pymdown-extensions, Snippets (sections, base path): https://facelessuser.github.io/pymdown-extensions/extensions/snippets
- Material for MkDocs 9.8.1 release notes (end-of-life date): https://github.com/squidfunk/mkdocs-material/releases/tag/9.8.1
- Zensical, migrate from MkDocs (classic variant): https://zensical.org/docs/compatibility/mkdocs/migration/
