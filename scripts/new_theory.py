from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "theory.md"

FOLDERS = {
    "searching": "searching",
    "data-structures": "data-structures",
    "ds": "data-structures",
    "graphs": "graphs",
    "graph": "graphs",
    "dp": "dp",
    "dynamic-programming": "dp",
    "math": "math",
}

DEFAULT_TAGS = {
    "searching": "searching",
    "data-structures": "implementation",
    "graphs": "graphs",
    "dp": "dp",
    "math": "math",
}


def yaml_scalar(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def yaml_list(values: list[str]) -> str:
    return "[" + ", ".join(yaml_scalar(value) for value in values) + "]"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a theory article from templates/theory.md."
    )
    parser.add_argument("category", choices=sorted(FOLDERS))
    parser.add_argument("slug", help="file slug, e.g. first-true or segment-tree")
    parser.add_argument("--title", default=None)
    parser.add_argument("--summary", default="One-line description of this technique.")
    parser.add_argument("--tags", default=None)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.slug):
        parser.error(f"slug '{args.slug}' must use lowercase letters, digits, and hyphens")

    folder = FOLDERS[args.category]
    destination = ROOT / "docs" / "theory" / folder / f"{args.slug}.md"
    if destination.exists() and not args.force:
        parser.error(f"{destination.relative_to(ROOT)} already exists (use --force)")

    title = args.title or args.slug.replace("-", " ").title()
    tags_arg = args.tags if args.tags is not None else DEFAULT_TAGS[folder]
    tags = [tag.strip() for tag in tags_arg.split(",") if tag.strip()]
    replacements = {
        "__TITLE_YAML__": yaml_scalar(title),
        "__SUMMARY_YAML__": yaml_scalar(args.summary),
        "__TITLE__": title,
        "__SUMMARY__": args.summary,
        "__TAGS__": yaml_list(tags) if tags else "[]",
        "__SLUG_YAML__": yaml_scalar(args.slug),
        "__SLUG__": args.slug,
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
