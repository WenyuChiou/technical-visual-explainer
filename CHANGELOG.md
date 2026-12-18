# Changelog

All notable changes to `technical-visual-explainer` are documented in this file.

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
