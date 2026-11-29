"""Run every trace generator, verify against the C++, write docs/**/viz/*.json.

    python traces/build.py            # write
    python traces/build.py --check    # CI: fail if committed JSON is stale
"""
import sys, json, re, html, importlib, pathlib, os
sys.path.insert(0, os.path.dirname(__file__))
from viz import run_cpp


def plain(code_lines):
    return [html.unescape(re.sub(r"<[^>]+>", "", l)) for l in code_lines]


def main(check=False):
    bad = 0
    for path in sorted(pathlib.Path(__file__).parent.glob("*.py")):
        if path.stem in ("build", "viz"):
            continue
        mod = importlib.import_module(path.stem)
        trace, result = mod.build()
        got = run_cpp(mod.SRC)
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
