![Technical Visual Explainer: Map, Draw, Check, with a connected detail view](docs/assets/readme-en.jpg)

# Technical Visual Explainer

**One unified visual hub for research: 4-step hybrid concept & architecture diagrams, domain-routed quantitative plots & tables, and connected talk sequences.**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill](skills/technical-visual-explainer/SKILL.md) · [Design records](docs/design/brief.md) · [QA record](docs/design/qa.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

A portable agent skill covering **every visual asset in the research lifecycle** without duplicate triggers:
- **Progressive talk & README visuals** (`progressive-views` + `visual-grammar`)
- **4-step hybrid concept, architecture & CS semantic diagrams** (`hybrid-composition-and-cs-primitives`)
- **Domain-routed reproducible data plots & publication tables** (`domain-plots-and-tables` + `paper_figure_kit.py`)

> **Clear Ecosystem Boundaries:** Empirical experiment/split auditing belongs to `research-analysis-verifier` (`research-hub`), while manuscript-level prose, caption, and `.docx`/`.tex` audit locks belong to [`academic-writing-skills`](https://github.com/WenyuChiou/academic-writing-skills). All code, templates, and synthetic examples here are 100% original MIT authoring.

## 1. 4-Step Hybrid Concept & System Diagram Workflow

1. **Explore 4–6 candidate compositions** first to choose the narrative reading order matched to the research question.
2. **Combine custom vector semantic primitives or bespoke text-free icons** — prioritize CS semantic geometry (attention/mask grids, `O(1)`/`O(n)`/`O(log n)` topologies, equations, metric tiles) over bloated clipart.
3. **Unify typography, domain palette, stroke weights, and arrow semantics** (solid = physical/data flow, dashed = parameter/control transfer, dotted = calibration/check).
4. **Export vector SVG + Type 42 PDF** (+ 300-DPI PNG inspection copy) and retain an editable **`.drawio`** or **PPTX** companion when manual editing is requested.

**Connected overview → detail (design example):** keeping stage order, names, and colored icon roles fixed while expanding Stage 1 below.

![AutoResearchAgent overview: a proposed research layer built on the existing Codex harness](docs/assets/example-overview.png)
![The same map with Stage 1 highlighted and its literature loop expanded](docs/assets/example-literature.png)

## 2. Domain-Routed Quantitative Plots & Publication Tables

Pick a discipline profile before plotting so panel tags, axis labels, and table geometry follow your target venue instead of one generic default:

| Domain Profile | Representative Venues | Panel Tag Default | Primary Visual & Table Idioms |
|---|---|---|---|
| `earth-hydro-engineering` | AGU *WRR*, Elsevier *JoH*, IEEE | **`(a)`**, **`(b)`**, **`(c)`** | Open L-axes, `Variable (SI unit)`, 95% CI bands, split-violins (`*`/`n.s.`), `booktabs` + `siunitx` tables |
| `cs-ai-ml` | NeurIPS, ICML, ICLR, ACL, CVPR | **`(a)`**, **`(b)`** (or bare `a`, `b` in *Nature MI*) | Printed slot widths (`3.45 in` / `7.05 in`), Pareto scatters (`↑`/`↓`), multi-seed variance bands, **Banded CS tables** |
| `nature-science-cell` | *Nature*, *Science*, *Cell*, *PNAS* | Bold **`a`**, **`b`** (*Nature*) or **`A`**, **`B`** (*Science/Cell*) | Strict Open L-axes (`89 mm` / `183 mm`), translucent ribbons + white-haloed markers, 3-rule tables |
| `social-psychometrics-apa` | Behavioral, Survey/SEM, Policy, APA 7 | **`(a)`**, **`(b)`** | Split-violins (`n=...`), 1:1 standardized `β` fill-coded scatter, **APA 7** tables (*`Note.`* General -> `^a` -> `*p`) |

| Hydrology & Coupled ABM (`(a)` / `(b)`) | CS Efficiency Pareto & Scaling (`(a)` / `(b)`) |
| :---: | :---: |
| ![Earth and Hydrology showcase with (a) and (b) panels](docs/assets/domain_hydro_agu_en.png) | ![CS Pareto frontier and multi-seed scaling showcase](docs/assets/domain_cs_pareto_en.png) |
| **Nature/Science Minimal (`a` / `b`)** | **Psychometrics Pathway & APA 7 Table** |
| ![Nature minimal open L-axes showcase with bold a and b tags](docs/assets/domain_nature_minimal_en.png) | ![APA pathway comparison and decimal-aligned table showcase](docs/assets/domain_apa_pathway_en.png) |

## Quick install

Install **only** [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/SKILL.md) (keep the repo README and `docs/` outside your skill loader). Copy it to `$CODEX_HOME/skills/` (or `~/.codex/skills/`), deploy via `ai-research-skills` (`deploy.ps1 -WithCompanions`), or ask a Codex installer:

```text
Install the skill from
https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer
```

Invoke `$technical-visual-explainer` once loaded (or read `SKILL.md` in other agents). Run full checks locally (Python 3.12+ + `matplotlib`):

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s skills/technical-visual-explainer/evals -p 'test_*.py' -v
```

## Copy-paste prompts

1. **4-step hybrid CS / system Figure 1 (`.svg` + `.pdf` + `.drawio`)**
   ```text
   Use $technical-visual-explainer (Mode 2) to propose 5 candidate Figure 1 compositions for this system, pick the cleanest narrative order, replace generic icons with semantic matrix/topology primitives, unify stroke weights and palette, and export vector SVG, Type 42 PDF, and a .drawio editable companion.
   ```
2. **Domain-routed quantitative figure & table**
   ```text
   Use $technical-visual-explainer (Mode 3, domain=earth-hydro-engineering) to plot these ensemble metrics using paper_figure_kit.py with (a)/(b) panel tags, Open L-axes, and a siunitx booktabs LaTeX table, then run scripts/audit_paper_figure.py before returning.
   ```
3. **Progressive talk sequence**
   ```text
   Use $technical-visual-explainer (Mode 1) to build a 3-slide overview-to-detail sequence. Keep the overview map, stage order, and icon colors fixed; highlight the active stage in navy and expand its branch/return loop below.
   ```

## 0–2 release rubric & helpers

Every rendered candidate is scored at actual viewing size (**0** = fail, **1** = unverified, **2** = pass) using [acceptance-and-failures](skills/technical-visual-explainer/references/acceptance-and-failures.md); do not replace an accepted figure until every applicable gate scores **2**:

| Gate | What a `2` requires |
|---|---|
| Meaning & direction | Input -> process -> output, branches, and counts match the content map |
| General-audience language | Unfamiliar terms expanded at first use; labels teach without floating guide boxes |
| Layout & legibility | Deliberate grid, balanced whitespace, readable at delivery width, no seams or clips |
| Print & PDF preflight *(plots/PDFs)* | Passes `audit_paper_figure.py` (`FIG001`–`FIG003`, `FIG006`–`FIG010`, Type 42 fonts, >= 900 px) |
| Editable handoff *(if asked)* | Native labels/connectors + movable layers survive edit -> save -> reopen |
| Replacement evidence *(if asked)* | Side-by-side check against the true accepted reference; fixes defects with no regression |

Helpers: [hybrid-composition-and-cs-primitives](skills/technical-visual-explainer/references/hybrid-composition-and-cs-primitives.md), [domain-plots-and-tables](skills/technical-visual-explainer/references/domain-plots-and-tables.md), [paper_figure_kit.py](skills/technical-visual-explainer/scripts/paper_figure_kit.py), [audit_paper_figure.py](skills/technical-visual-explainer/scripts/audit_paper_figure.py), [editable-companions](skills/technical-visual-explainer/references/editable-companions.md), [visual-grammar](skills/technical-visual-explainer/references/visual-grammar.md), [check_graph.py](skills/technical-visual-explainer/scripts/check_graph.py), and [hydrocnhs.md](skills/technical-visual-explainer/references/hydrocnhs.md). For slide scripts, pair with [Research Talk Coach](https://github.com/WenyuChiou/research-talk-coach).

## Acknowledgments & Upstream Inspirations

- [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw) (Apache-2.0) — inspired our multi-composition triage step, CS semantic diagram hierarchy, Banded LaTeX main tables, and PDF slot/font preflight discipline.
- [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers) (CC BY-NC 4.0) — inspired high-contrast multi-panel top-venue plotting patterns (Pareto frontiers, seed scaling, split-violins, jittered bar-error overlays).
- [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots) (MIT) — inspired minimalist scientific Matplotlib rcParams design.
