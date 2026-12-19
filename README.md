![An icon-first research workflow figure: numbered panels with generated icons, labeled arrows, and PASS / REVISE / HUMAN branches](docs/assets/readme-framework-en.png)

# Technical Visual Explainer

**One skill for the visual lifecycle of a research project: flowcharts, system architectures, progressive talk slides, and journal-ready plots & tables.**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill Guide](skills/technical-visual-explainer/SKILL.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

## What It Draws

| What you need | How it works | Outputs |
|---|---|---|
| **Flowcharts & System Architectures** *(Figure 1, workflows, coupled models)* | Keeps a figure you already accepted and changes only what you ask; otherwise compares 4–6 layouts. `flowchart_kit.py` writes `.svg` + `.drawio` with one color and icon per role, text that stays at least 6 pt at print width, and enforced `PASS` / `REVISE` / `HUMAN` branches | `SVG` · `.drawio` · `PDF/PNG` |
| **Progressive Talk & README Visuals** *(overview → stage zoom)* | Keeps one fixed overview ribbon, highlights the active stage, and expands internal branches below | `PNG` · `SVG` · `PPTX` |
| **Publication Plots & Tables** *(AGU/Hydro, CS/ML, Nature/Science, APA 7)* | Applies venue-matched panel tags (`(a)` / `a` / `A`), Open L-axes, and reproducible `Matplotlib` / LaTeX scripts | `PNG` · `PDF` · `LaTeX` |

## Examples

### Flowcharts & System Architectures
`flowchart_kit.py` gives each role one color that color-blind readers can still tell apart and one filled icon, wraps long labels instead of shrinking them, and draws explicit verification branches. The two figures below are its built-in presets, and [`docs/examples/framework_demo_en.json`](docs/examples/framework_demo_en.json) is an example spec you can adapt. The figure at the top of this page shows the hybrid style for papers and talks: one small generated line icon per numbered panel, a concrete example going in and coming out, and vector text and arrows ([`docs/examples/make_readme_hero.py`](docs/examples/make_readme_hero.py)); it is a generic example with no empirical results. Its icons are the skill's bundled set in the style of AI-agent framework figures, and [icon sets](skills/technical-visual-explainer/references/icon-sets.md) explains how to make a matching set of your own.

![Stage 1: Literature progressive overview-to-detail flowchart with role colors and icons](docs/assets/mode2_literature_demo_en.png)
![Coupled Hydro-ABM workflow with train/val split bar, coupling tensor, and PASS/REVISE/HUMAN branches](docs/assets/mode2_hybrid_flowchart_en.png)

A paper-style framework figure in the same hybrid style: a simple tool-using LLM agent with a planner, an actor, a critic and a memory, the environment it acts on, and the person who gives the task. The actor calls tools step by step until it has a draft answer; the critic passes it on or writes a lesson into memory for the next attempt ([`docs/examples/make_agent_framework.py`](docs/examples/make_agent_framework.py); generic design, no empirical results).

![Framework figure of a simple tool-using LLM agent: planner, actor, critic and memory inside the agent, with the environment, the result, and PASS / REVISE branches](docs/assets/agent-framework-en.png)

### Venue-Matched Plots & Tables

| Hydrology & Coupled ABM (`(a)` / `(b)`) | CS Efficiency Pareto & Scaling (`(a)` / `(b)`) |
| :---: | :---: |
| ![Earth and Hydrology showcase with (a) and (b) panels](docs/assets/domain_hydro_agu_en.png) | ![CS Pareto frontier and multi-seed scaling showcase](docs/assets/domain_cs_pareto_en.png) |
| **Nature / Science Minimal (`a` / `b`)** | **Psychometrics Pathway & APA 7 Table** |
| ![Nature minimal open L-axes showcase with bold a and b tags](docs/assets/domain_nature_minimal_en.png) | ![APA pathway comparison and decimal-aligned table showcase](docs/assets/domain_apa_pathway_en.png) |

## Quick Start

Install **only** [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/SKILL.md) (keep this README and `docs/` outside your skill loader). Copy it to `$CODEX_HOME/skills/`, deploy via `ai-research-skills` (`deploy.ps1 -WithCompanions`), or ask your installer:

```text
Install the skill from
https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer
```

### Copy-Paste Prompts
1. **System Flowchart / Figure 1:**
   `Use $technical-visual-explainer to compare layout options for this pipeline, generate vector SVG and .drawio via flowchart_kit.py with explicit PASS/REVISE branches, render Type 42 PDF / 300-DPI PNG, and check it with audit_paper_figure.py --print-width 7.`
2. **Venue-Matched Plot & Table:**
   `Use $technical-visual-explainer (earth-hydro-engineering) to plot these metrics with (a)/(b) Open L-axes and a booktabs LaTeX table, then verify it with audit_paper_figure.py.`
3. **Progressive Talk Slides:**
   `Use $technical-visual-explainer to build a progressive overview-to-detail sequence keeping the top stage ribbon fixed while expanding the active stage loop below.`

## Quality Checks & Credits

- **Built-in checks:** Branch topology check (`check_graph.py`), role-palette check for normal and color-blind vision (`check_palette.py`), vector SVG (`flowchart_kit.py` -> `.svg` + `.drawio`) + Type 42 PDF + PNG preflight (`audit_paper_figure.py`, `FIG001`–`FIG003` / `FIG006`–`FIG012`, where `FIG012` flags text under 6 pt at the print width), and a 0–2 visual rubric ([acceptance criteria](skills/technical-visual-explainer/references/acceptance-and-failures.md)).
- **Companion skills:** Experiment/split checks live in `research-hub`; manuscript prose/caption checks (`FIG004`–`FIG005`) live in [`academic-writing-skills`](https://github.com/WenyuChiou/academic-writing-skills); presentation scripts live in [`research-talk-coach`](https://github.com/WenyuChiou/research-talk-coach).
- **Upstream inspirations (100% original MIT code):** Layout exploration & Figure 1 hierarchy from [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw) (Apache-2.0); multi-panel chart idioms from [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers) (CC BY-NC 4.0); minimalist Matplotlib styling from [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots) (MIT).
