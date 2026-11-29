from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = ROOT / "docs" / "fonts"

FONTS = {
    "JetBrainsMono-LICENSE.txt": "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/OFL.txt",
    "JetBrainsMono-Variable.woff2": "https://cdn.jsdelivr.net/npm/@fontsource-variable/jetbrains-mono@5.2.5/files/jetbrains-mono-latin-wght-normal.woff2",
    "SourceSerif4-LICENSE.txt": "https://raw.githubusercontent.com/adobe-fonts/source-serif/release/LICENSE.md",
    "SourceSerif4Variable-Roman.woff2": "https://raw.githubusercontent.com/adobe-fonts/source-serif/release/WOFF2/VAR/SourceSerif4Variable-Roman.ttf.woff2",
    "SourceSerif4Variable-Italic.woff2": "https://raw.githubusercontent.com/adobe-fonts/source-serif/release/WOFF2/VAR/SourceSerif4Variable-Italic.ttf.woff2",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Download self-hosted web fonts.")
    parser.add_argument("--out", default=str(DEFAULT_OUTPUT), help="Output directory")
    args = parser.parse_args()

    output = Path(args.out).expanduser()
    output.mkdir(parents=True, exist_ok=True)

    for name, url in FONTS.items():
        with urlopen(url, timeout=60) as response:
            data = response.read()
        target = output / name
        target.write_bytes(data)
        print(target.relative_to(ROOT))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
