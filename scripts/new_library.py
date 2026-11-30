from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "library.md"


def yaml_scalar(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def yaml_list(values: list[str]) -> str:
    return "[" + ", ".join(yaml_scalar(value) for value in values) + "]"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a library snippet from templates/library.md."
    )
    parser.add_argument("name", help="file name, e.g. segment-tree")
    parser.add_argument("--title", default=None)
    parser.add_argument("--summary", default="Reusable implementation worth copying again.")
    parser.add_argument("--tags", default="implementation")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.name):
        parser.error(f"name '{args.name}' must use lowercase letters, digits, and hyphens")

    destination = ROOT / "docs" / "library" / f"{args.name}.md"
    if destination.exists() and not args.force:
        parser.error(f"{destination.relative_to(ROOT)} already exists (use --force)")

    title = args.title or args.name.replace("-", " ").title()
    tags = [tag.strip() for tag in args.tags.split(",") if tag.strip()]
    replacements = {
        "__TITLE_YAML__": yaml_scalar(title),
        "__SUMMARY_YAML__": yaml_scalar(args.summary),
        "__TITLE__": title,
        "__SUMMARY__": args.summary,
        "__TAGS__": yaml_list(tags) if tags else "[]",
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
