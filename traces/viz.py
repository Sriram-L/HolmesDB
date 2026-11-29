"""Tiny helper for building visualizer traces (schema v1)."""
import json, re, subprocess, tempfile, os, shutil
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
    """Compile and run the C++ file; return stdout (None if no usable compiler)."""
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, "a.out")
        for cc in ("g++", "clang++"):
            if shutil.which(cc) is None:
                continue
            try:
                subprocess.run([cc, "-O0", "-std=c++17", src_path, "-o", exe], check=True, capture_output=True)
            except subprocess.CalledProcessError:
                continue
            return subprocess.run([exe], check=True, capture_output=True, text=True).stdout.strip()
        return None
