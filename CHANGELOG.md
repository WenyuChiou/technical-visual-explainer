# Changelog

All notable changes to `technical-visual-explainer` are documented in this file.

## [Unreleased]

## [1.2.0] - 2026-12-20

### Added
- **Manifest-driven visual preflight (`scripts/audit_figures_manifest.py`):** read-only auditor for `.paper/figures.yml` checking safe relative paths (symlink/junction/reserved-name rejection), precondition `figure_sha256` / `generating_script.sha256` verification (`ERROR`, exit `2` on mismatch), per-entry `print_width_in` / `min_print_pt` auditing via `audit_paper_figure.audit_single_path`, explicit `palette` color-blindness checks (`PAL001`), `SKIPPED` handling for `embedded-in-*` sentinels, `NO_CHECKS` (exit `1`) when zero figures are checkable, and optional atomic `--sidecar-out` JSON reporting (never mutates `.paper/figures.yml`; fails exit `2` if PyYAML is absent).
- Extracted reusable `audit_single_path()` helper from `scripts/audit_paper_figure.py`.
- Added `evals/test_figures_manifest.py` and updated CI to install `pyyaml`.

## [1.1.2] - 2026-12-19

### Fixed

- **YAML frontmatter parsing (`skills/technical-visual-explainer/SKILL.md`):** converted `description:` to a folded block scalar (`>-`) so strict `yaml.safe_load` loaders parse the unquoted `: ` in `visuals: progressive` without raising `ScannerError`.

### Added

- **Role palette check (`scripts/check_palette.py`):** OKLab color distances under normal and simulated color-blind
  vision, with PASS / WARN / FAIL.
- **Print-size check (`FIG012` in `scripts/audit_paper_figure.py`):** flags SVG text under 6 pt at the print width
  (default 7 in).
- **Bundled line-icon set (`assets/icons/agent-workflow/`):** 13 icons for AI-agent framework figures, with a recipe
  for making a matching set (`references/icon-sets.md`).
- **Example figures:** an icon-led README top figure (`docs/examples/make_readme_hero.py`) and a paper framework
  figure of a tool-using LLM agent (`docs/examples/make_agent_framework.py`), in English and Traditional Chinese.

### Changed

- **`scripts/flowchart_kit.py`:** labels at a fixed size so text prints at 6 pt or more at 7 in, long labels wrap
  instead of shrinking, one color and one icon per role from a palette that passes `check_palette.py`.
- **`SKILL.md` and references:** keep a figure the user already accepted and change only what was asked; icon-led
  framework figures show one small icon and one 1–3 word label per module in a quiet frame.
- **`README.md` and `README.zh-TW.md`:** rewritten for a first-time reader: title first, plain-language table, Quick
  start before the examples, one-line captions.

## [1.1.1] - 2026-12-18

### Added

- **Deterministic Mode 2 Flowchart Builder (`scripts/flowchart_kit.py`):** pure Python 3.12 stdlib generator producing Nippon Colors semantic-primitive `.svg` diagrams and synchronized editable `.drawio` companions (`--preset literature`, `--preset hydro-abm`), verified by `scripts/check_graph.py`.
- **SVG Geometry & Style Preflight (`FIG011` in `scripts/audit_paper_figure.py`):** checks overlapping node boxes, 2D affine transforms, CSS precedence, `<tspan>` micro-font text, and container overflow/clipping.
- **LF Line-Ending Guard (`.gitattributes`):** cross-platform LF parity for `docs/design/skill-source-hashes.json`.

### Changed

- Streamlined `README.md` and `README.zh-TW.md` with Mode 2 flowchart showcases (`docs/assets/mode2_literature_demo_en.png`, `docs/assets/mode2_hybrid_flowchart_en.png`).

## [1.1.0] - 2026-12-18

### Added

- **Unified 3-Mode Visual Workflow (`SKILL.md`):** consolidated progressive talk/README views (Mode 1), 4-step hybrid concept/architecture diagrams with CS semantic primitives (Mode 2), and domain-routed quantitative plots and tables (Mode 3).
- **Publication Plotting & Preflight (`scripts/paper_figure_kit.py`, `assets/publication_clean.mplstyle`, `scripts/audit_paper_figure.py`):** discipline presets (`earth-hydro-engineering`, `cs-ai-ml`, `nature-science-cell`, `social-psychometrics-apa`) and Type 42 PDF / PNG preflight (`FIG001`–`FIG003`, `FIG006`–`FIG010`), crediting `xzx34/PaperDraw`, `ChenLiu-1996/figures4papers`, and `garrettj403/SciencePlots`.

## [1.0.0] - 2026-09-10

### Added

- Initial MIT publication of the portable `technical-visual-explainer` skill (`SKILL.md`, `references/`, `scripts/check_graph.py`, `agents/openai.yaml`), bilingual `README.md` / `README.zh-TW.md`, `tests/test_package.py`, and CI package checks (with rubric and source-hash sync on 2026-12-16).
