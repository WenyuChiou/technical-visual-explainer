# Technical Visual Explainer

**A skill for AI coding assistants that draws research figures: framework and workflow diagrams, step-by-step talk
visuals, and journal-ready plots and tables.**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill guide](skills/technical-visual-explainer/SKILL.md)

[![Version: v1.1.1](https://img.shields.io/badge/version-v1.1.1-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

![A workflow figure drawn by the skill: numbered modules with line icons, labeled arrows, and PASS / REVISE / HUMAN branches](docs/assets/readme-framework-en.png)

*A workflow figure drawn by this skill: numbered modules with line icons, labeled arrows, and check branches. Generic
example, no real data.*

## What it draws

| You need | What the skill does | Files |
|---|---|---|
| **Framework and workflow figures** *(paper Figure 1, pipelines, coupled models)* | Compares 4–6 layouts for a new figure; for a figure you already accepted, changes only what you ask. One color and one icon per role, and the `PASS` / `REVISE` / `HUMAN` branches drawn out | SVG · .drawio · PDF/PNG |
| **Talk and README visuals** *(overview, then one stage in detail)* | Keeps one overview strip fixed, highlights the current stage, and expands it below | PNG · SVG · PPTX |
| **Journal plots and tables** *(AGU/hydrology, CS/ML, Nature/Science, APA 7)* | Uses the venue's panel labels (`(a)` / `a` / `A`) and axis style, from scripts you can rerun | PNG · PDF · LaTeX |

Before delivery the skill checks each figure: text at least 6 pt when printed, colors that color-blind readers can
tell apart, and every branch connected.

## Quick start

You need an AI coding assistant that loads skills from folders with a `SKILL.md` file, and Python 3 with matplotlib
and numpy for the plot scripts.

1. Install the whole [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/) folder (keep
   `references/`, `scripts/` and `assets/` with it) in one of three ways:
   - copy it to your assistant's skills folder: Claude Code `~/.claude/skills/`, Codex `$CODEX_HOME/skills/`,
     Gemini `~/.gemini/skills/`, Antigravity `~/.agents/skills/`, Cursor `~/.cursor/skills/`;
   - install it with [`ai-research-skills`](https://github.com/WenyuChiou/ai-research-skills)
     (`bash scripts/deploy.sh --with-companions`, or `.\scripts\deploy.ps1 -WithCompanions` on Windows);
   - or ask your assistant: `Install the skill from https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer`.

   Keep this README and `docs/` out of the skills folder.
2. Ask in plain words, for example:
   - `Use the technical-visual-explainer skill to draw Figure 1 for this pipeline as editable SVG and .drawio files.`
   - `Use the technical-visual-explainer skill to plot these results as a two-panel figure for a hydrology journal, with a LaTeX table.`
   - `Use the technical-visual-explainer skill to make talk slides that zoom from the overview into each stage.`

## Examples

All examples are generic, with no real data. How each one is made: [`docs/examples/`](docs/examples/README.md).

**Paper framework figure:** a simple tool-using LLM agent with a planner, an actor, a critic and a memory.

![Framework figure of a simple tool-using LLM agent: planner, actor, critic and memory inside the agent, with the environment, the result, and PASS / REVISE branches](docs/assets/agent-framework-en.png)

**Detailed workflow:** a coupled hydrology and agent-based model with its check branches.

![Coupled hydrology and agent-based model workflow with a train/validation split bar, a coupling matrix, and PASS / REVISE / HUMAN branches](docs/assets/mode2_hybrid_flowchart_en.png)

**Talk visual:** the overview strip on top, the active stage expanded below.

![Progressive talk visual: an overview strip on top and the literature stage expanded below with its check branches](docs/assets/mode2_literature_demo_en.png)

**Journal plots and tables:**

| Hydrology `(a)` / `(b)` | CS/ML Pareto front and scaling |
| :---: | :---: |
| ![Hydrology showcase with (a) and (b) panels](docs/assets/domain_hydro_agu_en.png) | ![CS Pareto frontier and multi-seed scaling showcase](docs/assets/domain_cs_pareto_en.png) |
| **Nature / Science `a` / `b`** | **Psychometrics pathway and APA 7 table** |
| ![Nature-style minimal axes with bold a and b tags](docs/assets/domain_nature_minimal_en.png) | ![APA pathway comparison and decimal-aligned table](docs/assets/domain_apa_pathway_en.png) |

## Checks and credits

- **Checks:** branch structure, palette for normal and color-blind vision, and a print check of SVG, PDF and PNG
  files (fonts, resolution, text size). The full list and the scoring rubric:
  [acceptance criteria](skills/technical-visual-explainer/references/acceptance-and-failures.md).
- **Companion skills:** experiment and data-split checks (`research-analysis-verifier`) in
  [`research-hub`](https://github.com/WenyuChiou/research-hub); manuscript and caption checks in
  [`academic-writing-skills`](https://github.com/WenyuChiou/academic-writing-skills); talk scripts in
  [`research-talk-coach`](https://github.com/WenyuChiou/research-talk-coach).
- **Inspired by** (all code here is original, MIT): layout exploration and Figure 1 hierarchy from
  [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw) (Apache-2.0); multi-panel chart idioms from
  [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers) (CC BY-NC 4.0); minimalist
  Matplotlib styling from [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots) (MIT).
