from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "problem.md"

FOLDERS = {
    "cf": "codeforces",
    "codeforces": "codeforces",
    "at": "atcoder",
    "atcoder": "atcoder",
    "cses": "cses",
}

PLATFORMS = {
    "cf": "Codeforces",
    "codeforces": "Codeforces",
    "at": "AtCoder",
    "atcoder": "AtCoder",
    "cses": "CSES",
}


def yaml_list(values: list[str]) -> str:
    return "[" + ", ".join(values) + "]"


def make_problem_id(platform: str, parts: list[str]) -> str:
    if platform in ("cf", "codeforces") and len(parts) >= 2:
        return "".join(parts)
    if platform in ("at", "atcoder"):
        return "_".join(parts)
    return "-".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a problem note from templates/problem.md."
    )
    parser.add_argument("platform", choices=sorted(FOLDERS))
    parser.add_argument("parts", nargs="+", help="e.g. 1850 D, abc300 e, or 1620")
    parser.add_argument("--title", default=None)
    parser.add_argument("--url", default="")
    parser.add_argument("--rating", default=None)
    parser.add_argument("--tags", default="implementation")
    parser.add_argument("--theory", default="")
    parser.add_argument("--verdict", default="AC")
    parser.add_argument("--date", default=dt.date.today().isoformat())
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    problem_id = make_problem_id(args.platform, args.parts)
    if not re.fullmatch(r"[A-Za-z0-9_-]+", problem_id):
        parser.error(f"problem id '{problem_id}' contains unsupported characters")

    destination = (
        ROOT / "docs" / "problems" / FOLDERS[args.platform] / f"{problem_id}.md"
    )
    if destination.exists() and not args.force:
        parser.error(f"{destination.relative_to(ROOT)} already exists (use --force)")

    tags = [tag.strip() for tag in args.tags.split(",") if tag.strip()]
    theory = [slug.strip() for slug in args.theory.split(",") if slug.strip()]
    replacements = {
        "__PLATFORM__": PLATFORMS[args.platform],
        "__PROBLEM_ID__": problem_id,
        "__TITLE__": args.title or problem_id,
        "__URL__": args.url,
        "__RATING__": args.rating if args.rating is not None else "null",
        "__TAGS__": yaml_list(tags) if tags else "[]",
        "__THEORY__": yaml_list(theory),
        "__VERDICT__": args.verdict,
        "__DATE__": args.date,
    }

    content = TEMPLATE.read_text(encoding="utf-8")
    for placeholder, value in replacements.items():
        content = content.replace(placeholder, value)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")
    print(destination.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
