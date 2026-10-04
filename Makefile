.DEFAULT_GOAL := help
SHELL := /bin/zsh

PKG_NAME     := kpihx-banner
PKG_DIR_NAME := kpihx_banner
PKG_DIR      := src/$(PKG_DIR_NAME)
VERSION      := $(shell grep -m 1 version pyproject.toml | tr -s ' ' | tr -d '"' | tr -d "'" | cut -d= -f2 | xargs)

UV     := $(shell command -v uv 2>/dev/null || echo uv)
PYTHON := $(UV) run python

OUT_DIR   := assets/outputs
LOGO_DIR  := assets/inputs/logos
SELECTORS ?=

PY_FILES := $(shell $(UV) run python -c 'from pathlib import Path; print(" ".join(map(str, Path("$(PKG_DIR)").rglob("*.py"))))')

.PHONY: help check smoke banners banners-svg logos uv-install uv-link uv-uninstall uv-build uv-publish push push-tags status log release clean

help:  ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?##' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "  %-15s %s\n", $$1, $$2}'

# ── Quality ──────────────────────────────────────────────────────────────────

check: smoke  ## Lint + format-check + type-check + tests
	@$(UV) run ruff check $(PKG_DIR)
	@$(UV) run ruff format --check $(PKG_DIR)
	@$(PYTHON) -m py_compile $(PY_FILES)
	@$(UV) run pyright $(PKG_DIR)
	@$(UV) run pytest -q

smoke:  ## Smoke test — import the package and check the asset layout resolves
	@$(PYTHON) -c "import $(PKG_DIR_NAME)"
	@$(PYTHON) -c "from $(PKG_DIR_NAME).config import LOGO_PATH, NATURAL_EARTH_SHP, OUTPUTS_DIR; \
	assert LOGO_PATH.exists(), LOGO_PATH; \
	assert NATURAL_EARTH_SHP.exists(), NATURAL_EARTH_SHP; \
	OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)"
	@echo "✅ smoke test passed"

# ── Banners ──────────────────────────────────────────────────────────────────

banners:  ## Render every variant into assets/outputs (make banners SELECTORS=6 expedition)
	@$(UV) run $(PKG_NAME) banners $(SELECTORS)

banners-svg:  ## Same, but keep the editable SVG next to the PNGs
	@$(UV) run $(PKG_NAME) banners $(SELECTORS) --svg

logos:  ## Report which milestone logos are present or missing
	@$(UV) run $(PKG_NAME) banners --help > /dev/null
	@$(PYTHON) -c "from $(PKG_DIR_NAME).cli import _missing_logos; \
	m = _missing_logos(); print('logos manquants :', ', '.join(m) if m else 'aucun')"

# ── Install / Uninstall (uv tool) ────────────────────────────────────────────

uv-install:  ## Install via uv tool (non-editable)
	@$(UV) tool install . --force
	@echo "✅ $(PKG_NAME) installed"

uv-link:  ## Install editable (dev) — CLI always uses the current checkout
	@$(UV) tool install --editable . --force
	@echo "✅ $(PKG_NAME) linked (editable)"

uv-uninstall:  ## Uninstall the uv tool
	@$(UV) tool uninstall $(PKG_NAME) 2>/dev/null || true
	@echo "✅ $(PKG_NAME) uninstalled"

# ── Build / Publish ──────────────────────────────────────────────────────────

uv-build:  ## Build sdist + wheel
	@rm -rf dist
	@echo "🏗️  Building $(PKG_NAME) v$(VERSION)..."
	@$(UV) build

uv-publish: uv-build  ## Publish to PyPI (requires UV_PUBLISH_TOKEN already in the environment)
	@echo "🚀 Publishing v$(VERSION) to PyPI..."
	@$(UV) publish

# ── Git ──────────────────────────────────────────────────────────────────────

push:  ## Push current branch to all remotes
	@branch="$$(git branch --show-current)"; \
	for remote in $$(git remote); do \
		echo "==> pushing $$branch to $$remote"; \
		git push "$$remote" "$$branch"; \
	done

push-tags:  ## Push all tags to all remotes
	@for remote in $$(git remote); do git push "$$remote" --tags; done

status:  ## git status --short
	@git status --short

log:  ## Last 10 commits oneline
	@git log --oneline -10

release: check push uv-publish push-tags  ## Full release: check → push → publish → push tags

# ── Housekeeping ─────────────────────────────────────────────────────────────

clean:  ## Remove rendered banners and build artifacts
	@rm -f $(OUT_DIR)/*.png $(OUT_DIR)/*.svg
	@rm -rf dist
	@echo "✅ cleaned"