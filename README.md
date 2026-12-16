![Technical Visual Explainer: Map, Draw, Check, with a connected detail view](docs/assets/readme-en.jpg)

# Technical Visual Explainer

**Turn a topic and references into a clear diagram—with details that stay connected to the big picture.**

[English](README.md) · [繁體中文](README.zh-TW.md) · [Skill](skills/technical-visual-explainer/SKILL.md) · [Design records](docs/design/brief.md) · [QA record](docs/design/qa.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Package checks](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml/badge.svg)](https://github.com/WenyuChiou/technical-visual-explainer/actions/workflows/check.yml)

A portable agent skill for workflows, architectures, mechanisms, coupled systems, and progressive talk sequences. It guides your agent to map relationships first, pick the right visual form, inspect the actual rendered image at delivery size, and hand off clean editable files when requested. Measured data belongs in reproducible Python/R plots, not image generation.

## What it builds & visual selection

| Reader's question | Visual form |
|---|---|
| What happens next? | Workflow with explicit branches, checks, and return targets |
| What is built on what? | Layered architecture with clear boundaries and dependencies |
| How does this part work? | Detail view anchored to the same overview map |
| How do alternatives differ? | Parallel comparison on a shared basis |
| How does one system affect another? | Mechanism or coupling diagram (non-agent causal flow) |

**Connected overview → detail (design example):** keeping stage order, names, and colored icon roles fixed while expanding Stage 1 below.

![AutoResearchAgent overview: a proposed research layer built on the existing Codex harness](docs/assets/example-overview.png)
![The same map with Stage 1 highlighted and its literature loop expanded](docs/assets/example-literature.png)

## Quick install

Install **only** [`skills/technical-visual-explainer/`](skills/technical-visual-explainer/SKILL.md) (keep the repo README and `docs/` outside your skill loader). Copy it to `$CODEX_HOME/skills/` (or `~/.codex/skills/`) or ask a Codex installer:

```text
Install the skill from
https://github.com/WenyuChiou/technical-visual-explainer/tree/main/skills/technical-visual-explainer
```

Invoke `$technical-visual-explainer` once loaded (or read `SKILL.md` in other agents). Run package checks with Python 3.12+: `python -m unittest discover -s tests -v` and `python -m unittest discover -s skills/technical-visual-explainer/evals -p 'test_*.py' -v`.

## 3 copy-paste prompts

1. **Single README overview**
   ```text
   Use $technical-visual-explainer to explain this system from the attached notes for CS students. Make one white-background overview for a README with filled role-colored icons and short labels. Inspect at 900px wide.
   ```
2. **Progressive talk sequence**
   ```text
   Use $technical-visual-explainer to build a 3-slide overview-to-detail sequence. Keep the overview map, stage order, and icon colors fixed; highlight the active stage in navy and expand its branch/return loop below.
   ```
3. **Editable PPTX / SVG companion**
   ```text
   Use $technical-visual-explainer with editable-companions to generate text-free illustration layers and assemble an editable PowerPoint/SVG master with native text and attached connectors. Export the PNG and test edit-save-reopen.
   ```

## 0–2 release rubric

Every rendered candidate is scored at actual viewing size (**0** = fail, **1** = unverified, **2** = pass) using [acceptance-and-failures](skills/technical-visual-explainer/references/acceptance-and-failures.md); do not replace an accepted figure until every applicable gate scores **2**:

| Gate | What a `2` requires |
|---|---|
| Meaning & direction | Input → process → output, branches, and counts match the content map |
| General-audience language | Unfamiliar terms expanded at first use; labels teach without floating guide boxes |
| Layout & legibility | Deliberate grid, balanced whitespace, readable at delivery width, no seams or clips |
| Editable handoff *(if asked)* | Native labels/connectors + movable layers survive edit → save → reopen |
| Replacement evidence *(if asked)* | Side-by-side check against the true accepted reference; fixes defects with no regression |

Optional helpers: [editable-companions](skills/technical-visual-explainer/references/editable-companions.md), [visual-grammar](skills/technical-visual-explainer/references/visual-grammar.md), [check_graph.py](skills/technical-visual-explainer/scripts/check_graph.py), and [hydrocnhs.md](skills/technical-visual-explainer/references/hydrocnhs.md). For slide decks and speaking scripts, pair with [Research Talk Coach](https://github.com/WenyuChiou/research-talk-coach).
