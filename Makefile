PYTHON ?= python3

.PHONY: all build check measure page pack studio sync

all: build check measure page pack studio

build:
	$(PYTHON) source/build.py

check:
	$(PYTHON) source/check.py

measure:
	$(PYTHON) source/measure.py

page:
	$(PYTHON) source/page.py

pack:
	$(PYTHON) source/pack.py

studio:
	$(PYTHON) source/studio.py

sync:
	$(PYTHON) source/sync.py
