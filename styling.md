# Project X: Styling Plan

> A minimal, programmer-flavored visual system for the Project X site: calm surfaces, a monospace voice for structure, a serif voice for reading, and one accent color.

Status: **proposal**. Last updated: 2026-11-29.

This plan assumes the project built from `plan.md` (M0 to M7 done). I have not seen your current `extra.css` or `main.py`, so every CSS rule below is a reference to merge in and test, not a drop-in replacement. Where a rule may collide with something you already have (theorem counters, verdict markup), it says so.

---

## 0. The decision in one table

| Layer | Choice |
|---|---|
| Direction | **"Terminal-paper"**: a flat page that reads like good documentation opened in your editor |
| Palette | **Catppuccin**: Mocha for dark mode, a Latte-derived light mode with darkened code colors, **mauve** as the single accent |
| Prose font | **Source Serif 4** (keep) |
| UI, headings, code, tables | **JetBrains Mono** (replaces Inter) |
| Surfaces | Flat. 1px hairlines, 4px radius, no shadows, no gradients, no filled banners |
| Signature touches | `##` markers before headings, mono metadata (tags, verdict pills), thin underlined links |
| Math | MathJax, unchanged |

Why this combination:

1. **A monospace voice for structure and a serif voice for reading** is the single strongest "programmer" signal that still keeps long explanations comfortable. Prose stays serif, and everything that is a label, a number, or code is mono.
2. **Catppuccin has a coherent light and dark pair** and a large ecosystem, so the site can match the editor and terminal you already use.
3. **Contrast is checked, not assumed.** I measured the stock Latte colors, and several code colors fail on a light background (see section 3). The light palette here is adjusted so every text and code color reaches at least 4.5:1.

---

## 1. Read this first: the platform underneath is in its final maintenance period

The styling below is built on Material for MkDocs, so its status matters.

- Material for MkDocs is in maintenance mode: only critical fixes and security updates. Releases 9.8.0 (October 2026) and 9.8.1 (November 2026) moved the end-of-life date from November 5, 2026 to **May 5, 2027**, and 9.8 requires Python 3.11 or newer. (An earlier version of this plan quoted the older November 2026 date from the 9.7.7 notes; the 9.8.x notes supersede it.)
- The successor is Zensical, from the same team. Its migration guide says an existing project can be built straight from its current `mkdocs.yml`, using either `mkdocs build` or `zensical build`. Its compatibility page adds that extra CSS and JavaScript keep working under the classic theme, and that template overrides rarely need edits.
- The migration guide recommends the classic variant for existing projects, set with `theme: variant: classic`.
- Not yet verified: whether Zensical supports the **`macros`** plugin (your `practice()` lists and problem tables depend on it) and the **`tags`** plugin. Zensical's docs only mention a growing list of replacements for popular plugins, so test this before migrating.

What this means for styling:

- **Write CSS only.** No template overrides, no theme partials. CSS variables and class selectors carry over to Zensical's classic variant.
- Keep `mkdocs` pinned below 2.0 (Material itself limits the version range for this reason).
- Add a time-boxed evaluation milestone (S8) to build the same project with `zensical build` and compare.

---

## 2. Direction and principles

1. **One accent.** Mauve for links, active navigation, and focus. Other hues appear only where they carry meaning (verdicts, admonition types, code tokens).
2. **Flat and quiet.** Hairline rules instead of boxes, shadows, or filled banners. The page should look the same in a screenshot and in print.
3. **Mono means data.** Anything that is a label, identifier, number, tag, or code is monospace. Anything meant to be read as sentences is serif.
4. **Content first.** Chrome (header, tabs, sidebar) is the same color as the page and recedes.
5. **Accessible by default.** At least 4.5:1 for text and code tokens in both modes.
6. **CSS only, variable-driven.** All colors are tokens, so changing the whole theme means editing one block.

---

## 3. Palette

Contrast ratios use the WCAG formula. "On page" is measured against the page background, "on code" against the code background.

### 3.1 Surfaces and text

| Role | Light | Dark | Notes |
|---|---|---|---|
| Page background | `#fbfbfd` | `#1e1e2e` | Dark is Catppuccin Mocha *base* |
| Code background | `#eef0f4` | `#181825` | Dark is Mocha *mantle* |
| Text | `#4c4f69` | `#cdd6f4` | 7.73:1 light, 11.34:1 dark (on page) |
| Muted text | `#5c5f77` | `#a6adc8` | 6.05:1 light, 7.37:1 dark |
| Hairline rule | `#dcdfe6` | `#313244` | Decorative only |
| **Accent / links** | `#8839ef` | `#cba6f7` | 5.24:1 light, 8.07:1 dark |

### 3.2 Semantic colors (verdicts, admonitions)

| Meaning | Light | Dark | Used for |
|---|---|---|---|
| Blue | `#1e66f5` | `#89b4fa` | Insight, HINT |
| Green | `#307820` | `#a6e3a1` | AC, example |
| Red | `#d20f39` | `#f38ba8` | WA |
| Orange | `#bc4501` | `#fab387` | Pitfall, TLE |
| Mauve (accent) | `#8839ef` | `#cba6f7` | Theorem, lemma, claim, UPSOLVED |
| Muted | `#5c5f77` | `#a6adc8` | Proof, remark |

### 3.3 Code tokens

| Token | Light (on `#eef0f4`) | Dark (on `#181825`) | Material variable |
|---|---|---|---|
| Comment | `#686b7e` | `#7f849c` | `--md-code-hl-comment-color` |
| Keyword | `#8839ef` | `#cba6f7` | `--md-code-hl-keyword-color` |
| String | `#307820` | `#a6e3a1` | `--md-code-hl-string-color` |
| Number | `#bc4501` | `#fab387` | `--md-code-hl-number-color` |
| Constant | `#bc4501` | `#fab387` | `--md-code-hl-constant-color` |
| Function | `#145ff5` | `#89b4fa` | `--md-code-hl-function-color` |
| Operator | `#03729f` | `#89dceb` | `--md-code-hl-operator-color` |
| Punctuation | `#676a7f` | `#9399b2` | `--md-code-hl-punctuation-color` |
| Special | `#c31e97` | `#f5c2e7` | `--md-code-hl-special-color` |
| Type | `#976014` | `#f9e2af` | direct rule on `.kt`, `.nc` |
| Name / variable | `#4c4f69` | `#cdd6f4` | `--md-code-hl-name-color`, `--md-code-hl-variable-color` |

Every light token is at least 4.6:1 on the light code background, and every dark token is at least 4.7:1 on the dark one.

### 3.4 Why the light palette is adjusted

Measured against the stock Catppuccin Latte background (`#eff1f5`), the standard Latte colors for peach (2.64:1), yellow (2.31:1), green (2.96:1), sky (2.47:1), and pink (2.34:1) are far below the 4.5:1 threshold, so they would make code hard to read in light mode. I kept each hue and darkened it until it passed. The dark palette is stock Mocha, which already passes comfortably.

---

## 4. Typography

### 4.1 Faces

| Use | Face | Notes |
|---|---|---|
| Prose | **Source Serif 4** | Already self-hosted from M2 |
| Everything else | **JetBrains Mono** (variable, weights 100 to 800) | OFL-1.1 licensed. Self-host the variable woff2 |

JetBrains Mono's repository states that it is licensed under OFL-1.1 and free to use commercially or not. The Fontsource package `@fontsource-variable/jetbrains-mono` bundles the CSS and variable woff2 files for self-hosting, covering weights 100 to 800. You can take the `.woff2` out of that package, or build it from the official repo.

Inter is no longer needed. Delete `docs/fonts/Inter*` once the new theme is in place.

### 4.2 Usage

| Element | Face | Size and weight | Notes |
|---|---|---|---|
| Body prose | Source Serif 4 | keep current size | Left-aligned by default (see below) |
| `h1` | JetBrains Mono | 1.9em, 700 | `letter-spacing: -0.015em` |
| `h2` | JetBrains Mono | 1.3em, 600 | Hairline rule below; `## ` marker |
| `h3` | JetBrains Mono | 1.05em, 600 | `### ` marker |
| Sidebar, tabs, header, search | JetBrains Mono | about 0.68rem | Tune by eye |
| Table headers, tags, verdict pills | JetBrains Mono | 0.68 to 0.72rem | Muted color |
| Code (block and inline) | JetBrains Mono | 0.82em in blocks | Ligatures **off** |
| Figure captions | Source Serif 4 italic | as is | |

### 4.3 Decisions worth making deliberately

- **Ligatures off in code.** JetBrains Mono ships with ligatures enabled, and a separate NL build exists for people who want none. In competitive programming, `<<`, `>>`, `<=`, `!=`, `->`, and `::` should look like exactly the characters they are. The CSS disables ligatures and contextual alternates, so you do not need the NL files.
- **Left-aligned prose instead of justified.** Justified text with frequent inline monospace creates uneven word gaps ("rivers"). Ragged-right is the safer default for code-heavy docs. If you prefer the paper look, restore `text-align: justify; hyphens: auto;` in one line.
- **Mono headings.** A mono `h1` at large size can look heavy. Weight 600 to 700 with slightly negative letter-spacing keeps it crisp. If it feels too loud, use weight 500.
- **Tabular numerals** in tables so rating, time, and date columns line up.

### 4.4 Fallback variant (if an all-mono chrome feels too busy)

Keep JetBrains Mono for headings, code, tags, and table headers only, and use a neutral sans (Inter, if you keep the files) for sidebar, tabs, and search. This is one CSS variable change (`--px-ui-font`) in the reference CSS.

---

## 5. Component spec

| Component | Treatment |
|---|---|
| Header | Page color, no shadow, mono site title. The bottom hairline is on the tab bar |
| Tabs | Mono, muted; active tab text in accent with a 2px accent underline |
| Sidebar | Mono, muted; active item in accent; no background highlight |
| Right TOC | Visible, muted, active heading in accent |
| Links | Accent color, 1px underline offset 0.2em, fading to full accent on hover |
| Headings | Mono; `##` / `###` markers in muted color, drawn with CSS so they are not selectable or searchable |
| Code block | 1px border, 4px radius, code background; optional filename bar in muted mono |
| Inline code | Code background, no border, 3px radius |
| Admonitions | Transparent, 1px border, 3px left border in the type color, mono uppercase title in the type color |
| Theorem-like boxes | Same as admonitions; keep your existing CSS counters (see section 6 warning) |
| Tables | No box, no zebra; hairline row rules; muted mono header; tabular numerals |
| Tags | Outlined mono chips, no fill |
| Verdict pills | Outlined mono pills: AC green, WA red, TLE orange, HINT blue, UPSOLVED mauve |
| Diagrams | Interactive visualizers built from the same tokens; see `visualizer.md` |
| Selection | Accent at 25% opacity |
| Focus | 2px accent outline |
| Footer | Muted; hide the "Made with Material" line |

---

## 6. Reference CSS

Create `docs/stylesheets/px-theme.css` and list it **after** `extra.css` in `mkdocs.yml`. It overrides Material's variables and a small set of selectors.

> **Merge warning.** If your existing theorem boxes draw "Theorem 1." with a counter on `.admonition-title::before`, do not hide or restyle that pseudo-element. This file does not touch it. Compare it against your current `extra.css` before enabling, and delete anything duplicated.

```css
/* ============================================================
   Project X: terminal-paper theme
   Loaded after extra.css. CSS variables only; no template overrides.
   ============================================================ */

/* ---------- fonts ---------- */
@font-face {
  font-family: "JetBrains Mono";
  src: url("../fonts/JetBrainsMono-Variable.woff2") format("woff2");
  font-weight: 100 800;
  font-style: normal;
  font-display: swap;
}

:root {
  --px-serif: "Source Serif 4", "Iowan Old Style", Georgia, serif;
  --px-mono: "JetBrains Mono", ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  --px-ui-font: var(--px-mono);          /* variant B: set to your sans */
  --px-radius: 4px;

  --md-text-font: "JetBrains Mono";      /* UI chrome (theme.font is false) */
  --md-code-font: "JetBrains Mono";
}

/* ---------- tokens: light ---------- */
[data-md-color-scheme="default"] {
  --px-bg: #fbfbfd;
  --px-bg-code: #eef0f4;
  --px-fg: #4c4f69;
  --px-muted: #5c5f77;
  --px-rule: #dcdfe6;
  --px-accent: #8839ef;

  --px-blue: #1e66f5;
  --px-green: #307820;
  --px-red: #d20f39;
  --px-orange: #bc4501;

  --px-tok-comment: #686b7e;
  --px-tok-keyword: #8839ef;
  --px-tok-string: #307820;
  --px-tok-number: #bc4501;
  --px-tok-function: #145ff5;
  --px-tok-operator: #03729f;
  --px-tok-punct: #676a7f;
  --px-tok-special: #c31e97;
  --px-tok-type: #976014;
}

/* ---------- tokens: dark (Catppuccin Mocha) ---------- */
[data-md-color-scheme="slate"] {
  --px-bg: #1e1e2e;
  --px-bg-code: #181825;
  --px-fg: #cdd6f4;
  --px-muted: #a6adc8;
  --px-rule: #313244;
  --px-accent: #cba6f7;

  --px-blue: #89b4fa;
  --px-green: #a6e3a1;
  --px-red: #f38ba8;
  --px-orange: #fab387;

  --px-tok-comment: #7f849c;
  --px-tok-keyword: #cba6f7;
  --px-tok-string: #a6e3a1;
  --px-tok-number: #fab387;
  --px-tok-function: #89b4fa;
  --px-tok-operator: #89dceb;
  --px-tok-punct: #9399b2;
  --px-tok-special: #f5c2e7;
  --px-tok-type: #f9e2af;
}

/* ---------- map tokens onto Material's variables ---------- */
[data-md-color-scheme="default"],
[data-md-color-scheme="slate"] {
  --md-default-bg-color: var(--px-bg);
  --md-default-fg-color: var(--px-fg);
  --md-default-fg-color--light: var(--px-muted);
  --md-default-fg-color--lighter: color-mix(in srgb, var(--px-fg) 30%, transparent);
  --md-default-fg-color--lightest: var(--px-rule);

  /* header and tabs use the primary color as their background */
  --md-primary-fg-color: var(--px-bg);
  --md-primary-bg-color: var(--px-fg);
  --md-primary-bg-color--light: var(--px-muted);
  --md-accent-fg-color: var(--px-accent);

  --md-typeset-color: var(--px-fg);
  --md-typeset-a-color: var(--px-accent);

  --md-code-bg-color: var(--px-bg-code);
  --md-code-fg-color: var(--px-fg);
  --md-code-hl-color: color-mix(in srgb, var(--px-accent) 14%, transparent);
  --md-code-hl-comment-color: var(--px-tok-comment);
  --md-code-hl-keyword-color: var(--px-tok-keyword);
  --md-code-hl-string-color: var(--px-tok-string);
  --md-code-hl-number-color: var(--px-tok-number);
  --md-code-hl-constant-color: var(--px-tok-number);
  --md-code-hl-function-color: var(--px-tok-function);
  --md-code-hl-operator-color: var(--px-tok-operator);
  --md-code-hl-punctuation-color: var(--px-tok-punct);
  --md-code-hl-special-color: var(--px-tok-special);
  --md-code-hl-name-color: var(--px-fg);
  --md-code-hl-variable-color: var(--px-fg);
  --md-code-hl-generic-color: var(--px-muted);

  --md-footer-bg-color: var(--px-bg);
  --md-footer-bg-color--dark: var(--px-bg);
  --md-footer-fg-color: var(--px-muted);
  --md-footer-fg-color--light: var(--px-muted);
}

/* ---------- chrome: flat, same color as the page ---------- */
body { font-family: var(--px-ui-font); }

.md-header,
.md-header--shadow,
.md-tabs { box-shadow: none; }
.md-tabs { border-bottom: 1px solid var(--px-rule); }

.md-header__title,
.md-tabs__link,
.md-nav,
.md-search__input,
.md-source { font-family: var(--px-ui-font); }

.md-tabs,
.md-nav { font-size: 0.68rem; }               /* tune by eye */

.md-tabs__link--active {
  color: var(--px-accent);
  opacity: 1;
  box-shadow: inset 0 -2px 0 var(--px-accent);
}
.md-nav__link--active { color: var(--px-accent); }

/* ---------- reading column ---------- */
.md-typeset { font-family: var(--px-serif); text-align: left; hyphens: manual; }
/* paper look instead: text-align: justify; hyphens: auto; */

.md-typeset h1,
.md-typeset h2,
.md-typeset h3,
.md-typeset h4 {
  font-family: var(--px-mono);
  color: var(--px-fg);
  letter-spacing: -0.015em;
}
.md-typeset h1 { font-size: 1.9em; font-weight: 700; }
.md-typeset h2 {
  font-size: 1.3em;
  font-weight: 600;
  padding-bottom: 0.3em;
  border-bottom: 1px solid var(--px-rule);
}
.md-typeset h3 { font-size: 1.05em; font-weight: 600; }

/* markdown-style markers, drawn by CSS (not selectable, not searchable) */
.md-typeset h2::before,
.md-typeset h3::before { color: var(--px-muted); font-weight: 400; }
.md-typeset h2::before { content: "## "; }
.md-typeset h3::before { content: "### "; }

.md-typeset a {
  text-decoration: underline;
  text-decoration-thickness: 1px;
  text-underline-offset: 0.2em;
  text-decoration-color: color-mix(in srgb, var(--px-accent) 45%, transparent);
}
.md-typeset a:hover { text-decoration-color: var(--px-accent); }

::selection { background: color-mix(in srgb, var(--px-accent) 25%, transparent); }
:focus-visible { outline: 2px solid var(--px-accent); outline-offset: 2px; }

/* ---------- code ---------- */
.md-typeset code,
.md-typeset pre,
.md-typeset kbd {
  font-family: var(--px-mono);
  font-variant-ligatures: none;                     /* << >> <= != -> :: stay literal */
  font-feature-settings: "calt" 0, "liga" 0;
}
.md-typeset pre > code { font-size: 0.82em; line-height: 1.55; }
.md-typeset .highlight {
  border: 1px solid var(--px-rule);
  border-radius: var(--px-radius);
  background: var(--px-bg-code);
}
.md-typeset code { border-radius: 3px; }
.md-typeset .highlight .filename {                  /* code fences with title="sol.cpp" */
  font-family: var(--px-mono);
  font-size: 0.68rem;
  color: var(--px-muted);
  border-bottom: 1px solid var(--px-rule);
}
/* Pygments classes Material has no variable for: type names */
.md-typeset .highlight .kt,
.md-typeset .highlight .nc { color: var(--px-tok-type); }

/* ---------- admonitions (colors only; your counters stay untouched) ---------- */
.md-typeset .admonition,
.md-typeset details {
  --adm: var(--px-accent);
  background: transparent;
  box-shadow: none;
  border: 1px solid var(--px-rule);
  border-left: 3px solid var(--adm);
  border-radius: var(--px-radius);
}
.md-typeset .admonition-title,
.md-typeset summary {
  background: transparent;
  font-family: var(--px-mono);
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--adm);
}
.md-typeset .admonition.insight,
.md-typeset .admonition.tip     { --adm: var(--px-blue); }
.md-typeset .admonition.pitfall,
.md-typeset .admonition.warning { --adm: var(--px-orange); }
.md-typeset .admonition.example { --adm: var(--px-green); }
.md-typeset .admonition.proof,
.md-typeset .admonition.remark,
.md-typeset .admonition.note    { --adm: var(--px-muted); }
/* theorem, lemma, claim keep the default accent (mauve) */

/* ---------- tables ---------- */
.md-typeset table:not([class]) {
  border: none;
  box-shadow: none;
  background: transparent;
  font-size: 0.85em;
}
.md-typeset table:not([class]) th {
  font-family: var(--px-mono);
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--px-muted);
  background: transparent;
  border-bottom: 1px solid var(--px-fg);
}
.md-typeset table:not([class]) td {
  border-top: 1px solid var(--px-rule);
  font-variant-numeric: tabular-nums;
}
.md-typeset table:not([class]) tbody tr:hover { background: transparent; }

/* ---------- tags and verdict pills ---------- */
.md-typeset .md-tag {
  background: transparent;
  border: 1px solid var(--px-rule);
  border-radius: var(--px-radius);
  font-family: var(--px-mono);
  font-size: 0.68rem;
  color: var(--px-muted);
}
/* requires the macro to emit <span class="verdict verdict-ac">AC</span> */
.verdict {
  font-family: var(--px-mono);
  font-size: 0.68rem;
  font-weight: 600;
  padding: 0.05em 0.45em;
  border: 1px solid currentColor;
  border-radius: var(--px-radius);
}
.verdict-ac       { color: var(--px-green); }
.verdict-wa       { color: var(--px-red); }
.verdict-tle      { color: var(--px-orange); }
.verdict-hint     { color: var(--px-blue); }
.verdict-upsolved { color: var(--px-accent); }

```

If a rule does not take effect, check the selector in the browser dev tools, since Material's class names can vary slightly between versions. In particular, if the `--md-text-font` override has no effect, set it on `body` instead of `:root`.

---

## 7. `mkdocs.yml` changes

```yaml
theme:
  font: false                 # unchanged: fonts are self-hosted
  # variant: classic          # add only when you evaluate Zensical (section 1)
  palette: ...                # unchanged: default + slate toggle

extra:
  generator: false            # hides "Made with Material for MkDocs"

extra_css:
  - stylesheets/extra.css
  - stylesheets/px-theme.css  # new, must come last
```

Files:

- Add `docs/fonts/JetBrainsMono-Variable.woff2`.
- Remove `docs/fonts/Inter*.woff2` and its `@font-face` from `extra.css`.

---

## 8. Diagrams

TikZ figures are no longer part of the project. Diagrams are interactive code visualizers that read the same `--px-*` tokens as the rest of the site, so they follow light and dark mode with no white cards or recompiling. The full spec is in `visualizer.md`.

---

## 9. PDF consistency (not planned)

PDF export has been dropped from the project, so this section is kept for reference only.

- The Pandoc/LaTeX export (`paper.tex`) can reuse the same hex colors through `xcolor` for links and theorem boxes.
- For code in the PDF path, the `catppuccin[pygments]` package registers a Pygments style for each Catppuccin flavor, including `catppuccin-latte` and `catppuccin-mocha`. If you use `minted`, setting one of these as the style should work, but I have not tested it with your template.
- This is not needed for the website, because Material colors code through its own CSS variables, not through a Pygments style.

---

## 10. Alternatives considered

These are my own assessments, not measurements, except where noted.

| Option | Verdict |
|---|---|
| **Catppuccin (chosen)** | Coherent light and dark pair, large ecosystem, many editor and terminal ports. Stock light colors need darkening for code (measured) |
| Gruvbox | Warm and retro, with strong character; heavier, and the warm cast competes with diagrams |
| Rose Pine | Very elegant and muted; lower-contrast in places, smaller ecosystem |
| Tokyo Night | Excellent dark mode; the light variant is weaker |
| Nord | Calm and cool; generally low contrast |
| GitHub-style neutral | Familiar and safe, but nothing distinctive |

For the monospace face, alternatives to JetBrains Mono that fit the same role are Geist Mono (quieter, more minimal), Commit Mono (neutral), Iosevka (narrow, fits more per line), and Fira Code. I chose JetBrains Mono because it is designed for long code reading, has a variable build with eight weights, and is easy to self-host.

---

## 11. Implementation milestones

- [ ] **S0: Baseline.** New branch. Screenshot the home page, a theory page (`binary-search`), the problems index, the tags page, and a code-heavy page in light and dark. Copy `extra.css` aside.
- [x] **S1: Fonts.** Add JetBrains Mono variable woff2, add `@font-face`, set `--md-text-font` and `--md-code-font`, confirm the network tab shows no external font requests. Remove Inter.
- [x] **S2: Palette.** Add the token blocks and the Material variable mapping. Check both modes.
- [x] **S3: Chrome.** Flat header, tabs, sidebar, TOC, footer, `extra.generator: false`.
- [x] **S4: Content.** Headings and `##` markers, links, code blocks, inline code, tables, tags. Merge admonition colors with the existing theorem counters.
- [x] **S5: Problems index.** Confirm what markup `practice()` and the problems table emit, then add `.verdict` pills.
- [x] **S6: Diagram theme.** Handled by `visualizer.md` (`px-viz.css` built from the same tokens).
- [ ] **S7: QA.** Run the checklist in section 12.
- [x] **S8: Zensical evaluation (time-boxed).** Migrated to pinned `zensical==0.1.4` with `theme: variant: classic`. Verified pages, search, tags, macros, MathJax, visualizer assets, and `document$` in the generated output.

---

## 12. QA checklist

- [ ] Body text, muted text, links, and every code token reach at least 4.5:1 in both modes (spot-check in browser dev tools).
- [ ] Inline math renders correctly inside mono headings and inside tables.
- [ ] Code blocks show `<<`, `>>`, `<=`, `!=`, `->`, `::` as separate literal characters.
- [ ] Light/dark toggle works and the choice persists across pages.
- [ ] Mobile (about 375px): header, tabs, and tables do not overflow; wide tables scroll inside their own container.
- [ ] Search highlight, tags page, and the problems table look consistent with the rest.
- [ ] Theorem numbering still counts correctly after the admonition changes.
- [ ] Printing a page (browser print) shows readable light colors with the navigation hidden.
- [ ] No requests to external font hosts.

---

## 13. Risks and open questions

### Risks

| Risk | Mitigation |
|---|---|
| Material for MkDocs reaches end of life on 2027-05-05 | CSS-only styling that carries to Zensical's classic variant; S8 evaluation; pin `mkdocs<2` |
| Zensical may not support `macros` or `tags` plugins yet | Verify in S8; fallback is a pre-build script that writes the generated Markdown |
| Material class names or variables differ from my references | Inspect in dev tools; the reference CSS is small and variable-driven |
| An all-mono chrome feels dense | Variant B (section 4.4): sans for sidebar, tabs, and search |
| Mono headings feel heavy | Lower weight to 500 or reduce `h1` size |
| Conflict with existing theorem counters | S4 merge step; do not restyle `.admonition-title::before` |
| Verdict pill markup does not exist yet | Confirm in S5, and change the macro to emit the classes |

### Open questions

1. Is **mauve** the right accent, or would you prefer blue (calmer next to math)?
2. Left-aligned prose (recommended) or keep justified?
3. Keep the `##` heading markers, or is that too decorative?
4. All-mono chrome, or sans for navigation (variant B)?
5. ~~Dark TikZ variant or white figure cards?~~ Resolved: TikZ removed; see `visualizer.md`.

---

## 14. Updates to `plan.md` once this is accepted

- Goal 5: change "Look like a research paper" to "Terminal-paper: monospace structure, serif prose, Catppuccin palette."
- Section 3, Fonts row: "Source Serif 4 (content) and JetBrains Mono (UI, headings, code), self-hosted."
- Section 6.1: replace the Inter lines with JetBrains Mono, and note left-aligned prose.
- Section 6.2: keep the theorem box types, with colors from section 3.2 of this plan.
- Risks table: update the Material row with the end-of-life date and the Zensical evaluation (S8).
- Milestones: add S0 to S8 as M9, or link to this file.

---

## References

- Material for MkDocs 9.7.7 release notes (end-of-life notice): https://github.com/squidfunk/mkdocs-material/releases/tag/9.7.7
- Zensical, migrate from MkDocs: https://zensical.org/docs/compatibility/mkdocs/migration/
- JetBrains Mono (license, ligature variant): https://github.com/JetBrains/JetBrainsMono
- Fontsource variable package: https://npmjs.com/package/@fontsource-variable/jetbrains-mono
- Catppuccin for Python (palette and Pygments styles): https://pypi.org/project/catppuccin/
