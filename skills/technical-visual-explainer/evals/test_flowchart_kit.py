"""Regression tests for flowchart_kit and SVG geometry/preflight FIG011."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import re
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

EVALS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = EVALS_DIR.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
REPO_ROOT = SKILL_ROOT.parent.parent


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


flowchart_kit = _load_module("flowchart_kit", SCRIPTS_DIR / "flowchart_kit.py")
auditor = _load_module("audit_paper_figure", SCRIPTS_DIR / "audit_paper_figure.py")
check_graph = _load_module("check_graph", SCRIPTS_DIR / "check_graph.py")
paper_kit = _load_module("paper_figure_kit", SCRIPTS_DIR / "paper_figure_kit.py")


class FlowchartKitTests(unittest.TestCase):
    def test_script_itself_passes_python_auditor(self):
        self.assertEqual(auditor.lint_python_script(SCRIPTS_DIR / "flowchart_kit.py"), [])

    def test_both_presets_validate_markers_primitives_and_drawio_parity(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            expected_drawio_tokens = {
                "hydro-abm": ("Coupled Hydro-ABM", "Train 1981–2008", "Q_t = f(", "Type 42 PDF"),
                "literature": ("Stage 1: Literature", "Screening funnel", "Claim × Study Support", "Refine search"),
            }
            for preset in ("hydro-abm", "literature"):
                with self.subTest(preset=preset):
                    spec = flowchart_kit.get_preset_spec(preset)
                    self.assertEqual(check_graph.audit(spec), [])
                    svg_text = flowchart_kit.render_flowchart_svg(spec)
                    drawio_text = flowchart_kit.render_flowchart_drawio(spec)

                    # Every SVG marker reference must resolve to a declared <marker id="...">
                    declared = set(re.findall(r'<marker\s+[^>]*id="([^"]+)"', svg_text))
                    referenced = set(re.findall(r'marker-end="url\(#([^)]+)\)"', svg_text))
                    self.assertTrue(referenced)
                    self.assertTrue(referenced <= declared, f"unresolved markers: {referenced - declared}")

                    svg_file = tmp_path / f"{preset}.svg"
                    svg_file.write_text(svg_text, encoding="utf-8")
                    self.assertEqual(auditor.lint_svg_file(svg_file), [])

                    drawio_root = ET.fromstring(drawio_text)
                    self.assertEqual(drawio_root.tag, "mxfile")
                    cells = drawio_root.findall(".//mxCell")
                    values = " ".join(c.attrib.get("value", "") for c in cells)
                    for tok in expected_drawio_tokens[preset]:
                        self.assertIn(tok, values, f"{preset} .drawio missing {tok!r}")

                    if preset == "hydro-abm":
                        self.assertNotIn("[Observed time-series trace]", values)
                        poly_edges = [c for c in cells if c.attrib.get("edge") == "1" and c.find(".//Array[@as='points']") is not None]
                        self.assertGreaterEqual(len(poly_edges), 2, "hydro-abm .drawio must include editable vector axis + hydrograph polyline")
                        peak_dots = [c for c in cells if "ellipse;" in c.attrib.get("style", "")]
                        self.assertEqual(len(peak_dots), 2)

    def test_invalid_or_missing_loops_and_resumption_topologies(self):
        bad_spec = flowchart_kit.demo_workflow_spec()
        bad_spec["edges"] = [e for e in bad_spec["edges"] if e.get("outcome") != "REVISE"]
        with self.assertRaises(ValueError):
            flowchart_kit.render_flowchart_svg(bad_spec)

        no_loop_decl = flowchart_kit.demo_workflow_spec()
        no_loop_decl.pop("loops", None)
        with self.assertRaises(ValueError):
            flowchart_kit.render_flowchart_svg(no_loop_decl)

        # Outcome-labeled cross-stage bypass edges must also be rejected explicitly
        bypass_outcome = flowchart_kit.demo_workflow_spec()
        bypass_outcome["edges"].append({"source": "forcing_data", "target": "coupled_sim", "outcome": "PASS"})
        with self.assertRaises(ValueError):
            flowchart_kit.render_flowchart_svg(bypass_outcome)
        with self.assertRaises(ValueError):
            flowchart_kit.render_flowchart_drawio(bypass_outcome)

        # Overview stage numbers mixing positional default and explicit collision must fail
        dup_stage = flowchart_kit.original_literature_spec()
        dup_stage["overview_stages"][0].pop("num", None)
        dup_stage["overview_stages"][1]["num"] = 1
        with self.assertRaises(ValueError):
            flowchart_kit.render_flowchart_svg(dup_stage)

        # Simple Start -> WAIT workflow without check diamond preserves both nodes and edges
        linear_wait = {
            "title": "Simple Scope Gate",
            "nodes": [
                {"id": "start", "role": "input", "label": "Start analysis"},
                {"id": "wait", "role": "human", "label": "WAIT: Approval"},
            ],
            "edges": [{"source": "start", "target": "wait", "label": "submit"}],
        }
        lin_svg = flowchart_kit.render_flowchart_svg(linear_wait)
        self.assertIn("WAIT: Approval", lin_svg)
        self.assertIn("submit", lin_svg)

        # Literature preset retains edge label on revise -> work segment
        lit = flowchart_kit.original_literature_spec()
        for e in lit["edges"]:
            if e["source"] == "refine_search":
                e["label"] = "retry query"
        lit_svg = flowchart_kit.render_flowchart_svg(lit)
        self.assertIn("retry query", lit_svg)

        # Valid human resumption & separate wait topologies render cleanly
        resumed = flowchart_kit.demo_workflow_spec()
        resumed["nodes"][-1]["label"] = "Researcher decides"
        resumed["edges"].append({"source": "human_decision", "target": "param_split", "label": "resume"})
        res_svg = flowchart_kit.render_flowchart_svg(resumed)
        self.assertIn("resume", res_svg)

    def test_multi_chips_resize_container_cleanly(self):
        spec = flowchart_kit.demo_workflow_spec()
        extra_items = [f"item_{i}.json" for i in range(1, 6)]
        for n in spec["nodes"]:
            if n["id"] == "verified_pkg":
                n["primitive"]["items"].extend(extra_items)  # 7 total items
        svg_text = flowchart_kit.render_flowchart_svg(spec)
        drawio_text = flowchart_kit.render_flowchart_drawio(spec)
        self.assertIn("item_5.json", svg_text)
        self.assertIn("item_5.json", drawio_text)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "seven_chips.svg"
            p.write_text(svg_text, encoding="utf-8")
            self.assertEqual(auditor.lint_svg_file(p), [])

    def test_svg_auditor_catches_fig010_and_fig011_defects_and_allows_rotated_matplotlib(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            # Real Matplotlib SVG with rotated ylabel must pass FIG011
            paper_kit.apply_domain_style("earth-hydro-engineering", "en")
            plt.rcParams["svg.fonttype"] = "none"
            fig, ax = plt.subplots(figsize=(6.3, 3.7))
            ax.plot([0, 1], [0, 1])
            ax.set_xlabel("Time (year)")
            ax.set_ylabel("Annual mean discharge (mm/day)")
            mpl_svg = tmp_path / "mpl_rotated.svg"
            fig.savefig(mpl_svg, format="svg")
            plt.close(fig)
            self.assertEqual(auditor.lint_svg_file(mpl_svg), [])

            malformed = tmp_path / "malformed.svg"
            malformed.write_text("<svg><unclosed></svg>", encoding="utf-8")
            self.assertEqual([f["code"] for f in auditor.lint_svg_file(malformed)], ["FIG010"])

            bad_vb = tmp_path / "bad_vb.svg"
            bad_vb.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -10 100"></svg>', encoding="utf-8")
            self.assertEqual([f["code"] for f in auditor.lint_svg_file(bad_vb)], ["FIG010"])

            overlap = tmp_path / "overlap.svg"
            overlap.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500">'
                '<g><rect data-node-box="true" data-node-id="a" x="40" y="40" width="200" height="120"/></g>'
                '<g transform="translate(150, 20)"><rect data-node-box="true" data-node-id="b" x="50" y="40" width="200" height="120"/></g>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertIn("FIG011", [f["code"] for f in auditor.lint_svg_file(overlap)])

            vertical_overflow = tmp_path / "v_overflow.svg"
            vertical_overflow.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500">'
                '<g><rect data-node-box="true" data-node-id="box" x="40" y="40" width="200" height="80"/>'
                '<text x="60" y="150" font-size="14">Outside Bottom</text></g>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertIn("FIG011", [f["code"] for f in auditor.lint_svg_file(vertical_overflow)])

            clipped = tmp_path / "clipped.svg"
            clipped.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500">'
                '<text x="970" y="40" font-size="16">Clipped Right Edge Label</text>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertIn("FIG011", [f["code"] for f in auditor.lint_svg_file(clipped)])

            micro_small_canvas = tmp_path / "micro_small.svg"
            micro_small_canvas.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">'
                '<g font-size="5"><text x="40" y="40">Too Tiny</text></g>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertIn("FIG011", [f["code"] for f in auditor.lint_svg_file(micro_small_canvas)])

            # Round 2 P1-05 exact style/tspan/scale regressions
            nested_tspan = tmp_path / "nested_tspan.svg"
            nested_tspan.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 200">'
                '<text x="40" y="50" font-size="12">A<tspan font-size="5">b</tspan></text>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertIn("FIG011", [f["code"] for f in auditor.lint_svg_file(nested_tspan)])

            font_weight_shorthand = tmp_path / "font_weight.svg"
            font_weight_shorthand.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 200">'
                '<text x="40" y="50" style="font:700 12px Arial">Bold Normal Text</text>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertEqual(auditor.lint_svg_file(font_weight_shorthand), [])

            font_override_order = tmp_path / "font_override.svg"
            font_override_order.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 200">'
                '<text x="40" y="50" style="font-size:12px; font:5px Arial">Tiny Override</text>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertIn("FIG011", [f["code"] for f in auditor.lint_svg_file(font_override_order)])

            scale_y_shrink = tmp_path / "scale_y.svg"
            scale_y_shrink.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 200">'
                '<text x="40" y="50" font-size="10" transform="scale(1 0.5)">Squashed Text</text>'
                "</svg>",
                encoding="utf-8",
            )
            self.assertIn("FIG011", [f["code"] for f in auditor.lint_svg_file(scale_y_shrink)])

    def test_showcase_flowchart_pngs_exist_in_repo_and_pass_auditor(self):
        if not (REPO_ROOT / "README.md").is_file():
            return
        for rel in ("docs/assets/mode2_literature_demo_en.png", "docs/assets/mode2_hybrid_flowchart_en.png"):
            png = REPO_ROOT / rel
            self.assertTrue(png.is_file(), f"Missing required README showcase PNG: {png}")
            self.assertEqual(auditor.lint_png_file(png, min_width=900), [], str(png))


if __name__ == "__main__":
    unittest.main()
