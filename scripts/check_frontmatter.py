from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import frontmatter

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
TAGS_FILE = ROOT / "scripts" / "tags.txt"
LIBRARY_DIR = DOCS / "library"

VERDICTS = {"AC", "WA", "TLE", "HINT", "UPSOLVED"}
REQUIRED_PROBLEM = {
    "platform",
    "problem_id",
    "title",
    "tags",
    "verdict",
    "solved_on",
}
REQUIRED_THEORY = {"title", "summary", "tags", "slug"}
REQUIRED_LIBRARY = {"title", "summary", "tags"}


def load_tags() -> set[str]:
    tags = set()
    for line in TAGS_FILE.read_text(encoding="utf-8").splitlines():
        tag = line.strip()
        if tag and not tag.startswith("#"):
            tags.add(tag)
    return tags


def load_yaml(path: Path) -> dict:
    return frontmatter.load(str(path)).metadata


def known_theory_slugs() -> set[str]:
    slugs = set()
    for path in (DOCS / "theory").rglob("*.md"):
        slug = load_yaml(path).get("slug")
        if isinstance(slug, str) and slug:
            slugs.add(slug)
    return slugs


def check_problem(path: Path, tags: set[str], slugs: set[str]) -> list[str]:
    errors: list[str] = []
    metadata = load_yaml(path)
    label = path.relative_to(ROOT).as_posix()

    for field in sorted(REQUIRED_PROBLEM - metadata.keys()):
        errors.append(f"{label}: missing required field '{field}'")

    platform = metadata.get("platform")
    if platform is not None and not isinstance(platform, str):
        errors.append(f"{label}: 'platform' must be a string")

    for field in ("problem_id", "title", "url"):
        value = metadata.get(field)
        if value is not None and not isinstance(value, str):
            errors.append(f"{label}: '{field}' must be a string")

    url = metadata.get("url")
    if url and not str(url).startswith(("http://", "https://")):
        errors.append(f"{label}: 'url' must start with http:// or https://")

    rating = metadata.get("rating")
    if rating is not None and not isinstance(rating, int):
        errors.append(f"{label}: 'rating' must be an integer when present")

    time_spent = metadata.get("time_spent_min")
    if time_spent is not None and not isinstance(time_spent, int):
        errors.append(f"{label}: 'time_spent_min' must be an integer when present")

    used_hint = metadata.get("used_hint")
    if used_hint is not None and not isinstance(used_hint, bool):
        errors.append(f"{label}: 'used_hint' must be true or false when present")

    verdict = metadata.get("verdict")
    if verdict is not None and verdict not in VERDICTS:
        errors.append(f"{label}: 'verdict' must be one of {sorted(VERDICTS)}")

    solved_on = metadata.get("solved_on")
    if solved_on is not None:
        try:
            dt.date.fromisoformat(str(solved_on))
        except ValueError:
            errors.append(f"{label}: 'solved_on' must be an ISO date (YYYY-MM-DD)")

    page_tags = metadata.get("tags")
    if page_tags is None:
        pass
    elif not isinstance(page_tags, list) or not page_tags:
        errors.append(f"{label}: 'tags' must be a non-empty list")
    else:
        for tag in page_tags:
            if not isinstance(tag, str):
                errors.append(f"{label}: tags must be strings")
            elif tag not in tags:
                errors.append(f"{label}: unknown tag '{tag}'")

    theory = metadata.get("theory")
    if theory is not None:
        if not isinstance(theory, list):
            errors.append(f"{label}: 'theory' must be a list of theory slugs")
        else:
            for slug in theory:
                if slug not in slugs:
                    errors.append(f"{label}: unknown theory slug '{slug}'")

    return errors


def _check_common(metadata: dict, required: set[str], label: str, tags: set[str]) -> list[str]:
    errors: list[str] = []
    for field in sorted(required - metadata.keys()):
        errors.append(f"{label}: missing required field '{field}'")
    for field in ("title", "summary", "slug"):
        value = metadata.get(field)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            errors.append(f"{label}: '{field}' must be a non-empty string when present")
    page_tags = metadata.get("tags")
    if page_tags is not None and (not isinstance(page_tags, list) or not page_tags):
        errors.append(f"{label}: 'tags' must be a non-empty list")
    elif isinstance(page_tags, list):
        for tag in page_tags:
            if not isinstance(tag, str):
                errors.append(f"{label}: tags must be strings")
            elif tag not in tags:
                errors.append(f"{label}: unknown tag '{tag}'")
    return errors


def check_theory(path: Path, tags: set[str]) -> tuple[list[str], str | None]:
    metadata = load_yaml(path)
    label = path.relative_to(ROOT).as_posix()
    errors = _check_common(metadata, REQUIRED_THEORY, label, tags)
    slug = metadata.get("slug")
    return errors, slug if isinstance(slug, str) and slug else None


def check_library(path: Path, tags: set[str]) -> list[str]:
    metadata = load_yaml(path)
    label = path.relative_to(ROOT).as_posix()
    return _check_common(metadata, REQUIRED_LIBRARY, label, tags)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate content frontmatter.")
    parser.add_argument("--docs", type=Path, default=DOCS, help="Docs directory to check")
    args = parser.parse_args()

    docs = args.docs.resolve()
    tags = load_tags()
    slugs = set()
    errors: list[str] = []

    theory_paths = sorted(
        path
        for path in (docs / "theory").rglob("*.md")
        if path.name != "index.md"
    )
    for path in theory_paths:
        page_errors, slug = check_theory(path, tags)
        errors.extend(page_errors)
        if slug:
            if slug in slugs:
                errors.append(f"{path.relative_to(ROOT)}: duplicate theory slug '{slug}'")
            slugs.add(slug)

    library_paths = sorted(
        path
        for path in (docs / "library").rglob("*.md")
        if path.name != "index.md"
    )
    for path in library_paths:
        errors.extend(check_library(path, tags))

    problem_paths = sorted(
        path
        for path in (docs / "problems").rglob("*.md")
        if path.name != "index.md"
    )
    seen_ids: set[str] = set()
    for path in problem_paths:
        errors.extend(check_problem(path, tags, slugs))
        problem_id = str(load_yaml(path).get("problem_id", ""))
        if problem_id:
            if problem_id in seen_ids:
                errors.append(f"{path.relative_to(ROOT)}: duplicate problem_id '{problem_id}'")
            seen_ids.add(problem_id)

    if errors:
        print(f"Frontmatter check failed with {len(errors)} error(s):")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"Frontmatter OK: {len(theory_paths)} theory page(s), "
        f"{len(problem_paths)} problem note(s), {len(library_paths)} library snippet(s), "
        f"{len(tags)} known tag(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
