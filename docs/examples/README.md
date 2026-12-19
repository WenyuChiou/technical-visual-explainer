# Example figure sources

Where each example figure in the READMEs comes from. All of them are generic, with no real data.

| Figure | Source | Images |
|---|---|---|
| README top figure (retrieval and answer check) | [`make_readme_hero.py`](make_readme_hero.py) | [`en`](../assets/readme-framework-en.png) · [`zh-TW`](../assets/readme-framework-zh-TW.png) |
| Paper framework figure (tool-using LLM agent) | [`make_agent_framework.py`](make_agent_framework.py) | [`en`](../assets/agent-framework-en.png) · [`zh-TW`](../assets/agent-framework-zh-TW.png) |
| Detailed workflow (coupled hydrology and agent model) | `flowchart_kit.py --preset hydro-abm` | [`en`](../assets/mode2_hybrid_flowchart_en.png) |
| Talk visual (overview, then the literature stage) | `flowchart_kit.py --preset literature` | [`en`](../assets/mode2_literature_demo_en.png) |
| Journal plots and tables (four venues) | [`scripts/generate_domain_examples.py`](../../scripts/generate_domain_examples.py) | [hydrology](../assets/domain_hydro_agu_en.png) · [CS/ML](../assets/domain_cs_pareto_en.png) · [Nature](../assets/domain_nature_minimal_en.png) · [APA](../assets/domain_apa_pathway_en.png) |
| Your own workflow | [`framework_demo_en.json`](framework_demo_en.json) · [`framework_demo_zh-TW.json`](framework_demo_zh-TW.json) | see below |

## Hybrid-style figures

The top figure and the paper framework figure follow the skill's rules for icon-led framework figures
([hybrid-composition-and-cs-primitives](../../skills/technical-visual-explainer/references/hybrid-composition-and-cs-primitives.md)):

- each module shows one small line icon and one label of 1–3 words, nothing else;
- each arrow names what flows along it;
- at most one concrete example, at the input or the output;
- a quiet frame: light gray modules, thin gray borders, thin dark arrows; color only in the icon accents, the number
  badges and the branches.

The icons are the skill's bundled set
([`assets/icons/agent-workflow/`](../../skills/technical-visual-explainer/assets/icons/agent-workflow/), 13 transparent
512 px PNGs); [`icon-sets.md`](../../skills/technical-visual-explainer/references/icon-sets.md) explains how they were
made and how to make your own. Text is never smaller than 6 pt when a figure prints 7 inches wide.

```bash
python docs/examples/make_agent_framework.py en agent-framework-en.svg
python skills/technical-visual-explainer/scripts/audit_paper_figure.py agent-framework-en.svg --print-width 7
```

Use `make_readme_hero.py` the same way, and `zh-TW` for the Chinese version. Export the SVG at 2x with any browser or
vector tool to get the PNG.

## flowchart_kit.py specs

[`flowchart_kit.py`](../../skills/technical-visual-explainer/scripts/flowchart_kit.py) draws detailed workflow
diagrams from a spec. The two JSON files here are example specs to adapt.

```bash
python skills/technical-visual-explainer/scripts/flowchart_kit.py docs/examples/framework_demo_en.json \
  --svg framework_demo_en.svg --drawio framework_demo_en.drawio
python skills/technical-visual-explainer/scripts/audit_paper_figure.py framework_demo_en.svg framework_demo_en.drawio \
  --print-width 7
```

The Chinese files keep the `WAIT`, `PASS`, `REVISE` and `HUMAN` keywords in English, because `check_graph.py` reads
them to check the branches.
