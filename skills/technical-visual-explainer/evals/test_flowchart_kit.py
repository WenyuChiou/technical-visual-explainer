"""Regression tests for flowchart_kit and SVG geometry/preflight FIG011."""
from __future__ import annotations

import copy
import importlib.util
import json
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
palette_checker = _load_module("check_palette", SCRIPTS_DIR / "check_palette.py")


def _row_spec(n_steps: int) -> dict:
    """A valid PASS / REVISE / HUMAN workflow with n_steps work steps in one row."""
    steps = [f"w{i}" for i in range(1, n_steps + 1)]
    nodes = [{"id": "inp", "role": "input", "label": "Inputs"}]
    nodes += [{"id": s, "role": "work", "label": f"Step {s[1:]}"} for s in steps]
    nodes += [{"id": "chk", "role": "check", "label": "Checked?"},
              {"id": "out", "role": "output", "label": "Accepted"},
              {"id": "fix", "role": "revise", "label": "Fix step"},
              {"id": "hum", "role": "human", "label": "WAIT: Owner"}]
    spine = ["inp", *steps, "chk"]
    edges = [{"source": a, "target": b} for a, b in zip(spine, spine[1:])]
    edges += [{"source": "chk", "target": "out", "outcome": "PASS", "label": "PASS"},
              {"source": "chk", "target": "fix", "outcome": "REVISE", "label": "REVISE"},
              {"source": "fix", "target": "w1", "label": "retry"},
              {"source": "chk", "target": "hum", "outcome": "HUMAN", "label": "HUMAN"}]
    return {"title": "Row test", "nodes": nodes, "edges": edges,
            "loops": [{"check": "chk", "work": "w1", "output": "out", "human": "hum"}]}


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
        for rel in ("docs/assets/mode2_literature_demo_en.png", "docs/assets/mode2_hybrid_flowchart_en.png",
                    "docs/assets/readme-framework-en.png", "docs/assets/readme-framework-zh-TW.png"):
            png = REPO_ROOT / rel
            self.assertTrue(png.is_file(), f"Missing required README showcase PNG: {png}")
            self.assertEqual(auditor.lint_png_file(png, min_width=900), [], str(png))

    def test_presets_and_readme_specs_print_at_6pt_at_7in(self):
        specs = {name: flowchart_kit.get_preset_spec(name) for name in ("hydro-abm", "literature")}
        for path in sorted((REPO_ROOT / "docs" / "examples").glob("*.json")):
            specs[path.name] = json.loads(path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(specs), 2)
        with tempfile.TemporaryDirectory() as tmp:
            for name, spec in specs.items():
                with self.subTest(spec=name):
                    svg_file = Path(tmp) / "fig.svg"
                    dio_file = Path(tmp) / "fig.drawio"
                    svg_file.write_text(flowchart_kit.render_flowchart_svg(copy.deepcopy(spec)), encoding="utf-8")
                    dio_file.write_text(flowchart_kit.render_flowchart_drawio(copy.deepcopy(spec)), encoding="utf-8")
                    self.assertEqual(auditor.lint_svg_file(svg_file, min_pt=6.0, print_width_in=7.0), [])
                    self.assertEqual(auditor.lint_drawio_file(dio_file, min_pt=6.0, print_width_in=7.0), [])

    def test_row_too_wide_for_print_is_refused_not_shrunk(self):
        svg = flowchart_kit.render_flowchart_svg(_row_spec(4))
        width = float(re.search(r'viewBox="0 0 ([0-9.]+)', svg).group(1))
        self.assertLessEqual(width, flowchart_kit._max_canvas_width({}))
        with self.assertRaisesRegex(ValueError, "too narrow for text that prints at 6 pt"):
            flowchart_kit.render_flowchart_svg(_row_spec(8))
        narrow = flowchart_kit.get_preset_spec("hydro-abm")
        narrow["print_width_in"] = 3.5
        with self.assertRaisesRegex(ValueError, "set a larger print_width_in"):
            flowchart_kit.render_flowchart_drawio(narrow)
        for bad in (0, -2, "wide", float("inf"), float("nan")):
            with self.assertRaisesRegex(ValueError, "print_width_in"):
                flowchart_kit.render_flowchart_svg({**_row_spec(2), "print_width_in": bad})

    def test_evidence_matrix_with_labels_too_long_is_refused_in_both_renderers(self):
        spec = flowchart_kit.get_preset_spec("literature")
        node = next(n for n in spec["nodes"] if (n.get("primitive") or {}).get("kind") == "evidence_matrix")
        node["primitive"]["rows"] = ["Claim_number_one_long", "C2", "C3"]
        for render in (flowchart_kit.render_flowchart_svg, flowchart_kit.render_flowchart_drawio):
            with self.assertRaisesRegex(ValueError, "evidence_matrix"):
                render(copy.deepcopy(spec))

    def test_svg_fig012_flags_text_that_prints_below_6pt(self):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 400" width="2000" height="400">'
               '<text x="10" y="50" font-size="20">Small at print size</text></svg>')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wide.svg"
            path.write_text(svg, encoding="utf-8")
            findings = auditor.lint_svg_file(path, min_pt=6.0, print_width_in=7.0)
            self.assertEqual([f["code"] for f in findings], ["FIG012"])
            self.assertIn("5.0 pt", findings[0]["message"])
            self.assertEqual([f["code"] for f in auditor.lint_svg_file(path)], ["FIG012"])
            self.assertEqual(auditor.lint_svg_file(path, min_pt=6.0, print_width_in=14.0), [])

    def test_distinct_role_palette_passes_palette_check(self):
        colors = sorted(set(flowchart_kit.ROLE_PALETTES["distinct"].values()))
        self.assertGreaterEqual(len(colors), 6)
        self.assertEqual(palette_checker.check_palette(colors)["status"], "PASS")
        svg = flowchart_kit.render_flowchart_svg(_row_spec(2))
        for role in ("input", "work", "check", "revise", "human"):
            self.assertIn(flowchart_kit.ROLE_PALETTES["distinct"][role].upper(), svg.upper(), role)
        with self.assertRaises(ValueError):
            flowchart_kit.render_flowchart_svg({**_row_spec(2), "palette": "rainbow"})

    def test_wrap_keeps_every_character_and_legend_text_can_be_translated(self):
        text = "A deliberately unbreakablesupercalifragilisticexpialidociouslabel here"
        lines = flowchart_kit._wrap(text, 20, 120)
        self.assertGreater(len(lines), 3)
        self.assertEqual("".join(lines).replace(" ", ""), text.replace(" ", ""))
        self.assertTrue(all(flowchart_kit._text_w(ln, 20) <= 120 for ln in lines), lines)
        spec = {**_row_spec(2), "legend_text": {"solid": "Main path (translated)"}}
        svg = flowchart_kit.render_flowchart_svg(spec)
        self.assertIn("Main path (translated)", svg)
        self.assertNotIn(">Primary flow<", svg)


if __name__ == "__main__":
    unittest.main()
