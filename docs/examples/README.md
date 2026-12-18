# README figure sources

## Top figure (hybrid style)

[`make_readme_hero.py`](make_readme_hero.py) draws the figure at the top of each README in the skill's hybrid style
for papers and talks. Each numbered panel holds one large generated icon and one core-concept label of one to three
words, and nothing else; a concrete example question goes in on the left and its answer comes out on the right; each
arrow names what flows along it. The frame stays quiet (light gray panels, thin gray borders, thin dark
arrows), so color comes only from the icons and the number badges. The icons are the skill's bundled set
([`assets/icons/agent-workflow/`](../../skills/technical-visual-explainer/assets/icons/agent-workflow/), nine 512 px
transparent PNG icons in the style of AI-agent framework figures; how they were made and how to make your own:
[`icon-sets.md`](../../skills/technical-visual-explainer/references/icon-sets.md)). Every word, arrow and branch is
vector SVG, and no text is smaller than 6 pt when the figure prints 7 inches wide. The workflow is a generic
retrieval-augmented answer-checking example with no empirical results.

| Language | README image |
|---|---|
| `en` | [`readme-framework-en.png`](../assets/readme-framework-en.png) |
| `zh-TW` | [`readme-framework-zh-TW.png`](../assets/readme-framework-zh-TW.png) |

```bash
python docs/examples/make_readme_hero.py en readme-framework-en.svg
python skills/technical-visual-explainer/scripts/audit_paper_figure.py readme-framework-en.svg --print-width 7
```

Export the SVG at 2x with any browser or vector tool to get the PNG.

## flowchart_kit.py specs

[`framework_demo_en.json`](framework_demo_en.json) and [`framework_demo_zh-TW.json`](framework_demo_zh-TW.json) are
example specs for [`flowchart_kit.py`](../../skills/technical-visual-explainer/scripts/flowchart_kit.py), the
deterministic generator for detailed workflow diagrams. The two flowchart examples in the README come from its
built-in presets (`--preset literature` -> `mode2_literature_demo_en.png`, `--preset hydro-abm` ->
`mode2_hybrid_flowchart_en.png`).

```bash
python skills/technical-visual-explainer/scripts/flowchart_kit.py docs/examples/framework_demo_en.json \
  --svg framework_demo_en.svg --drawio framework_demo_en.drawio
python skills/technical-visual-explainer/scripts/audit_paper_figure.py framework_demo_en.svg framework_demo_en.drawio \
  --print-width 7
```

The Chinese files keep the `WAIT`, `PASS`, `REVISE` and `HUMAN` keywords in English, because `check_graph.py` reads
them to check the branches.
