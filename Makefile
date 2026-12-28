PYTHON ?= build/venv/bin/python
VENV ?= $(patsubst %/bin/python,%,$(PYTHON))
export PATH := $(abspath $(VENV))/bin:$(PATH)
FONTS ?= fonts
MASTERS ?= build/masters
DEMO_BROWSER ?= chromium
SANITIZER_VERSION := 9.2.0

.PHONY: setup sanitizer-setup qa-setup fetch prepare build release site-font sources package edit check qa instance proof specimen drawings drawing-diff apply-drawings review verify-drawings verify-instances verify-web verify-demo verify-viewer catalog inventory master-proof check-interpolation check-alphabets desktop alphabets compare-alphabets offline-review studies lowercase-proof heros-proof

setup: $(VENV)/.installed

$(VENV)/.installed: requirements.lock
	test -x $(PYTHON) || python3 -m venv $(VENV)
	$(PYTHON) -m ensurepip --upgrade
	$(PYTHON) -m pip install -r requirements.lock
	touch $@

# Ubuntu 24.04's system sanitizer cannot decode the full math WOFF2s.
# Use the same version for the first check and the FontBakery profile.
sanitizer-setup: setup
	@if [ "$$($(PYTHON) -m ots --version 2>/dev/null)" != "ots $(SANITIZER_VERSION)" ]; then \
		$(PYTHON) -m pip install -r requirements-qa-build.lock && \
		$(PYTHON) -m pip install --no-build-isolation opentype-sanitizer==$(SANITIZER_VERSION); \
	fi
	@test "$$($(PYTHON) -m ots --version)" = "ots $(SANITIZER_VERSION)"

qa-setup: sanitizer-setup
	$(PYTHON) -m pip install -r requirements-qa.lock

fetch:
	python3 sources/fetch_sources.py

prepare: setup
	PYTHONHASHSEED=0 $(PYTHON) sources/pipeline.py prepare --masters $(MASTERS)

build: setup
	PYTHONHASHSEED=0 $(PYTHON) sources/pipeline.py build --masters $(MASTERS)

# Updates the checkout's distributed files; does not publish, tag or push.
release: setup
	PYTHONHASHSEED=0 $(PYTHON) sources/pipeline.py release --masters $(MASTERS)
	$(PYTHON) sources/site_font.py --fonts fonts

site-font: setup
	$(PYTHON) sources/site_font.py --fonts "$(FONTS)"

sources: setup
	$(PYTHON) sources/archive.py --masters $(MASTERS)

package: build
	$(PYTHON) sources/archive.py --binary

desktop: setup
	$(PYTHON) sources/archive.py --desktop --fonts "$(FONTS)"

alphabets: setup
	$(PYTHON) sources/archive.py --alphabets --fonts "$(FONTS)"

compare-alphabets: setup
	$(PYTHON) sources/compare_alphabets.py --fonts "$(FONTS)"

offline-review: setup
	$(PYTHON) sources/offline_review.py --fonts "$(FONTS)"

studies: setup
	$(PYTHON) sources/master_studies.py --fonts "$(FONTS)"

heros-proof: setup
	$(PYTHON) sources/compare_heros.py --fonts "$(FONTS)" \
		--offline build/dist/Anodyne-heros.html --archive review/Anodyne-heros.zip

edit: prepare
	$(PYTHON) sources/masters.py unpack $(MASTERS)/Roman/Anodyne-Roman.designspace $(MASTERS)/Italic/Anodyne-Italic.designspace

# Open the final four-axis drawings. Restrict a project with e.g.
# DRAW='--chars ÅÄÖ --glyphs A.sc' or include the maths using --set alphabets.
STYLE ?= Roman
DRAWING_PROJECT ?= build/drawings/$(STYLE)
DRAW_SOURCE = --fonts "$(FONTS)" --style "$(STYLE)" --project "$(DRAWING_PROJECT)"

drawings: setup
	$(PYTHON) sources/drawings.py export $(DRAW_SOURCE) $(DRAW)

drawing-diff: setup
	$(PYTHON) sources/drawings.py diff $(DRAW_SOURCE)

apply-drawings: setup
	$(PYTHON) sources/drawings.py apply $(DRAW_SOURCE)

review: setup
	$(PYTHON) sources/review.py --fonts "$(FONTS)" --out build/review --strict

inventory: qa-setup
	$(PYTHON) sources/render_inventory.py --fonts "$(FONTS)"

master-proof: qa-setup
	$(PYTHON) sources/render_masters.py --fonts "$(FONTS)"
	cp build/dist/Anodyne-masters.pdf images/Anodyne-masters.pdf

lowercase-proof: qa-setup
	$(PYTHON) sources/render_lowercase.py --fonts "$(FONTS)"

check-interpolation: setup
	$(PYTHON) sources/interpolation.py --fonts "$(FONTS)" --out build/review

check-alphabets: setup
	$(PYTHON) sources/verify_pairs.py --fonts "$(FONTS)" --out build/review $(ALPHABET_CHECK)

verify-drawings: setup
	$(PYTHON) sources/verify_masters.py --fonts "$(FONTS)" --out build/review

verify-web: setup
	$(PYTHON) sources/verify_web.py --fonts "$(FONTS)"

# The controls exercise the site in this checkout, including its font URLs.
verify-demo: setup
	$(PYTHON) sources/verify_demo.py --browser "$(DEMO_BROWSER)"

verify-viewer: review
	$(PYTHON) sources/verify_viewer.py --fonts "$(FONTS)" --reports build/review

catalog: review verify-drawings
	$(PYTHON) sources/catalog.py --fonts "$(FONTS)" --reports build/review

verify-instances: setup
	$(PYTHON) sources/verify_instances.py --fonts "$(FONTS)" $(INSTANCE_CHECK)

check: sanitizer-setup verify-instances
	ANODYNE_FONTS=$(FONTS) $(PYTHON) -m unittest discover -s tests
	$(PYTHON) sources/check.py --fonts $(FONTS) --sanitize --json build/qa.json

qa: check qa-setup
	$(PYTHON) sources/qa.py --fonts $(FONTS)

# AXES='--weight 550 --width 75 --grade 50'; add --italic if wanted.
instance: setup
	$(PYTHON) sources/instance.py $(AXES)

proof: setup
	$(PYTHON) sources/proof.py --fonts $(FONTS)

specimen: qa-setup
	$(PYTHON) sources/proof.py --fonts $(FONTS) --svg-only
	cp build/proofs/features.svg images/math-features.svg
	cp build/proofs/variations.svg images/math-variations.svg
	$(PYTHON) sources/render_text_specimen.py --fonts $(FONTS)
	$(PYTHON) sources/render_text_settings.py --fonts $(FONTS)
	$(PYTHON) sources/render_specimen.py --fonts $(FONTS)
	$(PYTHON) sources/render_greek_specimen.py --fonts $(FONTS)
	$(PYTHON) sources/render_review.py --fonts $(FONTS)
	$(PYTHON) sources/render_lowercase.py --fonts "$(FONTS)"
