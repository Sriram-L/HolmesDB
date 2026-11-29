from __future__ import annotations

import html
import posixpath
from pathlib import Path

import frontmatter

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
PROBLEMS_DIR = DOCS / "problems"

PLATFORM_SHORT = {
    "Codeforces": "CF",
    "AtCoder": "AT",
    "CSES": "CSES",
}


def _metadata(path: Path) -> dict:
    return frontmatter.load(str(path)).metadata


def _problem_records() -> list[tuple[dict, str]]:
    if not PROBLEMS_DIR.is_dir():
        return []

    records = []
    for path in sorted(PROBLEMS_DIR.rglob("*.md")):
        if path.name == "index.md":
            continue
        metadata = _metadata(path)
        if not metadata.get("problem_id"):
            continue
        records.append((metadata, path.relative_to(DOCS).as_posix()))
    return records


def _as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def _sort_key(record: tuple[dict, str]) -> tuple:
    metadata, _ = record
    solved = metadata.get("solved_on")
    solved = solved.isoformat() if hasattr(solved, "isoformat") else str(solved or "")
    rating = metadata.get("rating")
    try:
        rating_number = int(rating)
    except (TypeError, ValueError):
        rating_number = -1
    return (solved, rating_number, str(metadata.get("title", "")))


def _pretty_uri(src_uri: str) -> str:
    path = src_uri[:-3] if src_uri.endswith(".md") else src_uri
    if path.endswith("/index"):
        path = path[:-6]
    return path.strip("/")


def _current_dir(env) -> str:
    page = getattr(env, "page", None)
    current_uri = getattr(getattr(page, "file", None), "src_uri", None)
    if not current_uri:
        current_uri = getattr(page, "path", None) or "index.md"
    return posixpath.dirname(current_uri) or "."


def _href(env, src_uri: str) -> str:
    relative = posixpath.relpath(_pretty_uri(src_uri), start=_current_dir(env))
    if relative == ".":
        return "./"
    return relative.rstrip("/") + "/"


def _md_href(env, src_uri: str) -> str:
    return _href(env, src_uri)


def _rating(value) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _rating_bucket(value) -> str:
    rating = _rating(value)
    if rating is None:
        return "unrated"
    if rating < 1400:
        return "lt1400"
    if rating < 1800:
        return "1400-1799"
    if rating < 2200:
        return "1800-2199"
    return "2200+"


def _cell(value) -> str:
    return html.escape(str(value), quote=True)


VERDICT_CLASSES = {
    "AC": "verdict-ac",
    "WA": "verdict-wa",
    "TLE": "verdict-tle",
    "HINT": "verdict-hint",
    "UPSOLVED": "verdict-upsolved",
}


def _verdict(value) -> str:
    text = _cell(value)
    css_class = VERDICT_CLASSES.get(str(value).strip().upper())
    if css_class is None:
        return text
    return f'<span class="verdict {css_class}">{text}</span>'


def _label(metadata: dict) -> str:
    platform = str(metadata.get("platform", ""))
    short = PLATFORM_SHORT.get(platform, platform)
    problem_id = str(metadata.get("problem_id", ""))
    title = str(metadata.get("title", ""))
    return " ".join(part for part in (short, problem_id, title) if part)


def practice_rows(slug: str) -> list[tuple[dict, str]]:
    matches = []
    for record in _problem_records():
        metadata, src_uri = record
        if slug in _as_list(metadata.get("theory")):
            matches.append(record)
    return sorted(matches, key=_sort_key, reverse=True)


def define_env(env) -> None:
    @env.macro
    def practice(slug: str) -> str:
        rows = practice_rows(slug)
        if not rows:
            return "_No solved problems logged with this technique yet._"

        lines = [
            "| Problem | Rating | Verdict | Solved |",
            "|:---|---:|:---:|:---|",
        ]
        for metadata, src_uri in rows:
            label = _label(metadata).replace("|", "\\|")
            rating = _rating(metadata.get("rating"))
            rating_text = str(rating) if rating is not None else "—"
            lines.append(
                "| [{label}]({href}) | {rating} | {verdict} | {solved} |".format(
                    label=label,
                    href=_md_href(env, src_uri),
                    rating=rating_text,
                    verdict=_verdict(metadata.get("verdict", "")),
                    solved=_cell(metadata.get("solved_on", "")),
                )
            )
        return "\n".join(lines)

    @env.macro
    def problems_table() -> str:
        records = sorted(_problem_records(), key=_sort_key, reverse=True)
        platforms = sorted(
            {
                str(metadata.get("platform", ""))
                for metadata, _ in records
                if metadata.get("platform")
            }
        )
        verdicts = sorted(
            {
                str(metadata.get("verdict", ""))
                for metadata, _ in records
                if metadata.get("verdict")
            }
        )
        buckets = ["unrated", "lt1400", "1400-1799", "1800-2199", "2200+"]

        def options(values: list[str], labels: dict[str, str] | None = None) -> str:
            parts = ['<option value="">All</option>']
            for value in values:
                text = (labels or {}).get(value, value)
                parts.append(
                    f'<option value="{_cell(value)}">{_cell(text)}</option>'
                )
            return "".join(parts)

        filters = [
            '<div class="problem-filters">',
            '<label>Search <input type="search" data-filter="text" placeholder="title, id, tag"></label>',
            '<label>Platform <select data-filter="platform">'
            + options(platforms, PLATFORM_SHORT)
            + "</select></label>",
            '<label>Verdict <select data-filter="verdict">'
            + options(verdicts)
            + "</select></label>",
            '<label>Rating <select data-filter="rating">' + options(buckets) + "</select></label>",
            '<span class="problem-count" data-count></span>',
            "</div>",
        ]

        lines = [
            '<table class="problem-table">',
            "<thead><tr>",
            '<th data-sort="title">Problem</th>',
            '<th data-sort="platform">Platform</th>',
            '<th data-sort="rating">Rating</th>',
            '<th data-sort="verdict">Verdict</th>',
            '<th data-sort="solved">Solved</th>',
            '<th data-sort="tags">Tags</th>',
            "<th>Judge</th>",
            "</tr></thead>",
            "<tbody>",
        ]

        for metadata, src_uri in records:
            label = _label(metadata)
            href = _href(env, src_uri)
            platform = str(metadata.get("platform", ""))
            rating = _rating(metadata.get("rating"))
            rating_text = str(rating) if rating is not None else "—"
            verdict = str(metadata.get("verdict", ""))
            solved = str(metadata.get("solved_on", ""))
            tags = _as_list(metadata.get("tags"))
            tags_html = " ".join(
                f'<code>{_cell(tag)}</code>' for tag in tags
            )
            url = str(metadata.get("url", ""))
            judge = (
                f'<a href="{_cell(url)}" target="_blank" rel="noopener">link</a>'
                if url.startswith(("http://", "https://"))
                else "—"
            )
            lines.append(
                "<tr>"
                f'<td data-value="{_cell(label.lower())}"><a href="{_cell(href)}">{_cell(label)}</a></td>'
                f'<td data-value="{_cell(platform)}">{_cell(PLATFORM_SHORT.get(platform, platform))}</td>'
                f'<td data-value="{999999 if rating is None else rating}">{_cell(rating_text)}</td>'
                f'<td data-value="{_cell(verdict)}">{_verdict(verdict)}</td>'
                f'<td data-value="{_cell(solved)}">{_cell(solved)}</td>'
                f'<td data-value="{_cell(" ".join(map(str, tags)))}">{tags_html}</td>'
                f"<td>{judge}</td>"
                "</tr>"
            )

        lines.extend(["</tbody>", "</table>"])
        return "\n".join(filters + lines)
