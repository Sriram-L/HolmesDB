PY ?= .venv/bin/python
PIP ?= $(PY) -m pip
ZENSICAL ?= $(PY) -m zensical
PAGE ?=

.PHONY: install serve build check traces check-traces fonts clean

install:
	$(PIP) install -r requirements-dev.txt

serve:
	$(ZENSICAL) serve

build: check
	$(ZENSICAL) build --strict

check:
	$(PY) scripts/check_frontmatter.py

traces:
	$(PY) traces/build.py

check-traces:
	$(PY) traces/build.py --check

fonts:
	$(PY) scripts/build_fonts.py

clean:
	rm -rf site build
