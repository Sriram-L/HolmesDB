PY ?= .venv/bin/python
PIP ?= $(PY) -m pip
MKDOCS ?= $(PY) -m mkdocs
PAGE ?=

.PHONY: install serve build check traces check-traces fonts clean

install:
	$(PIP) install -r requirements-dev.txt

serve:
	$(MKDOCS) serve

build: check
	$(MKDOCS) build --strict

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
