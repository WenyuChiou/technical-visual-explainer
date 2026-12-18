# README figure sources

The figure at the top of each README is drawn by
[`flowchart_kit.py`](../../skills/technical-visual-explainer/scripts/flowchart_kit.py) from these specs. They show a
generic retrieval-augmented answer-checking workflow and carry no empirical results.

| Spec | README image |
|---|---|
| [`framework_demo_en.json`](framework_demo_en.json) | [`readme-framework-en.png`](../assets/readme-framework-en.png) |
| [`framework_demo_zh-TW.json`](framework_demo_zh-TW.json) | [`readme-framework-zh-TW.png`](../assets/readme-framework-zh-TW.png) |

The two flowchart examples in the README come from the built-in presets
(`--preset literature` -> `mode2_literature_demo_en.png`, `--preset hydro-abm` -> `mode2_hybrid_flowchart_en.png`).

To rebuild one, write the vector files, check them at the print width, then export the SVG at 2x with any browser or
vector tool:

```bash
python skills/technical-visual-explainer/scripts/flowchart_kit.py docs/examples/framework_demo_en.json \
  --svg framework_demo_en.svg --drawio framework_demo_en.drawio
python skills/technical-visual-explainer/scripts/audit_paper_figure.py framework_demo_en.svg framework_demo_en.drawio \
  --print-width 7
```

The Chinese spec keeps the `WAIT`, `PASS`, `REVISE` and `HUMAN` keywords in English, because
`check_graph.py` reads them to check the branches.
