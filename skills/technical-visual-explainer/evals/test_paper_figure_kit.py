import importlib.util
import json
import re
import sys
import tempfile
import unittest
import warnings
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_ROOT / "scripts"
REPO_ROOT = Path(__file__).resolve().parents[3]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


kit = _load_module("paper_figure_kit", SCRIPTS_DIR / "paper_figure_kit.py")
auditor = _load_module("audit_paper_figure", SCRIPTS_DIR / "audit_paper_figure.py")


class PaperFigureKitTests(unittest.TestCase):
    def test_mplstyle_uses_bare_hex_and_truetype_pdf_fonts(self):
        style_text = (SKILL_ROOT / "assets" / "publication_clean.mplstyle").read_text(encoding="utf-8")
        self.assertIn("pdf.fonttype: 42", style_text)
        self.assertIn("ps.fonttype: 42", style_text)
        self.assertIn("svg.fonttype: none", style_text)
        for line in style_text.splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and ":" in stripped:
                _, val = stripped.split(":", 1)
                self.assertNotIn("#", val, f"Unquoted # on mplstyle value line gets stripped by Matplotlib: {line}")

    def test_skill_manifest_and_references_cite_inspirations(self):
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for needle in (
            "PaperDraw",
            "figures4papers",
            "SciencePlots",
            "domain-plots-and-tables.md",
            "hybrid-composition-and-cs-primitives.md",
            "academic-writing-skills",
        ):
            self.assertIn(needle, skill_md)

        hybrid_md = (SKILL_ROOT / "references" / "hybrid-composition-and-cs-primitives.md").read_text(encoding="utf-8")
        self.assertIn("4–6", hybrid_md)
        self.assertIn(".drawio", hybrid_md)
        self.assertIn("xzx34/PaperDraw", hybrid_md)

        domain_md = (SKILL_ROOT / "references" / "domain-plots-and-tables.md").read_text(encoding="utf-8")
        for profile in ("earth-hydro-engineering", "cs-ai-ml", "nature-science-cell", "social-psychometrics-apa"):
            self.assertIn(profile, domain_md)
        self.assertIn("Banded Main Table", domain_md)
        self.assertIn("APA 7", domain_md)

    def test_format_panel_tag_by_domain_and_axis_label(self):
        self.assertEqual(kit.format_panel_tag("a", domain="earth-hydro-engineering"), "(a)")
        self.assertEqual(kit.format_panel_tag(1, domain="cs-ai-ml"), "(b)")
        self.assertEqual(kit.format_panel_tag("a", domain="nature-science-cell"), "a")
        self.assertEqual(kit.format_panel_tag("a", domain="science-cell"), "A")
        self.assertEqual(
            kit.axis_label_with_direction("Inference Latency", "ms", better="low"),
            "Inference Latency (ms) \u2193",
        )
        self.assertEqual(
            kit.axis_label_with_direction("Test Accuracy", "%", better="high"),
            "Test Accuracy (%) \u2191",
        )

    def test_scripts_and_showcase_pngs_pass_auditor(self):
        self.assertEqual(auditor.lint_python_script(SCRIPTS_DIR / "paper_figure_kit.py"), [])
        gen_script = REPO_ROOT / "scripts" / "generate_domain_examples.py"
        if gen_script.is_file():
            self.assertEqual(auditor.lint_python_script(gen_script), [])
        assets_dir = REPO_ROOT / "docs" / "assets"
        if assets_dir.is_dir():
            for name in (
                "domain_hydro_agu_en.png",
                "domain_cs_pareto_en.png",
                "domain_nature_minimal_en.png",
                "domain_apa_pathway_en.png",
            ):
                png = assets_dir / name
                if png.is_file():
                    self.assertEqual(auditor.lint_png_file(png, min_width=900), [])

    def test_pdf_type3_and_comment_exemption_lints(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bad_pdf = tmp_path / "bad_type3.pdf"
            bad_pdf.write_bytes(b"%PDF-1.4\n1 0 obj << /Type /Font /Subtype /Type3 >> endobj\n")
            hits = auditor.lint_pdf_file(bad_pdf)
            self.assertEqual([h["code"] for h in hits], ["FIG010"])

            comment_only = tmp_path / "comment_only.py"
            comment_only.write_text(
                "# publication_clean.mplstyle\nimport matplotlib.pyplot as plt\nfig, ax = plt.subplots()\n",
                encoding="utf-8",
            )
            self.assertEqual([h["code"] for h in auditor.lint_python_script(comment_only)], ["FIG003"])

            mathtext_vs_currency = tmp_path / "math_currency.py"
            mathtext_vs_currency.write_text(
                "import matplotlib.pyplot as plt\n"
                "plt.rcParams['axes.unicode_minus'] = False\n"
                "fig, ax = plt.subplots()\n"
                "ax.set_xlabel(r'$-1.5\\times 10^{-3}$')\n"
                "ax.set_ylabel(r'$-0.5 \\leq x$')\n"
                "a = '$-40K'\n"
                "b = '$-40 to $-20'\n",
                encoding="utf-8",
            )
            curr_hits = auditor.lint_python_script(mathtext_vs_currency)
            self.assertEqual([h["line"] for h in curr_hits], [6, 7])
            self.assertEqual([h["code"] for h in curr_hits], ["FIG003", "FIG003"])

            good_svg = tmp_path / "good.svg"
            good_svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"></svg>\n', encoding="utf-8")
            self.assertEqual(auditor.lint_svg_file(good_svg), [])

            bad_svg = tmp_path / "bad.svg"
            bad_svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>\n', encoding="utf-8")
            self.assertEqual([h["code"] for h in auditor.lint_svg_file(bad_svg)], ["FIG010"])

            truncated_pdf = tmp_path / "truncated.pdf"
            truncated_pdf.write_bytes(b"%PDF-1.4\n")
            try:
                import pymupdf  # noqa: F401
            except ImportError:
                pass
            else:
                self.assertEqual([h["code"] for h in auditor.lint_pdf_file(truncated_pdf)], ["FIG010"])

    def test_mismatched_lengths_raise_value_error(self):
        with self.assertRaises(ValueError):
            kit.plot_pareto_frontier(
                None, [1.0, 2.0], [0.8, 0.9], ["A", "B"], is_ours=[False, True], offsets=[(4.0, 4.0)]
            )
        with self.assertRaises(ValueError):
            kit.plot_split_violin(None, [[1.0]], [[2.0], [3.0]], ["Cat1"])
        with self.assertRaises(ValueError):
            kit.plot_pathway_comparison(None, [0.1, 0.2], [0.1], ["both", "none"], ["P1", "P2"])

    def test_live_domain_renders_and_type42_pdfs(self):
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            self.skipTest("matplotlib is not installed")

        cases = [
            ("earth-hydro-engineering", "en", "Basin Trajectory", "Water Year", "Runoff (%)"),
            ("cs-ai-ml", "zh-tw", "效率前緣", "延遲時間 (ms) \u2193", "準確率 (%) \u2191"),
            ("nature-science-cell", "zh-cn", "时间序列", "天数 (d)", "激活比例"),
            ("social-psychometrics-apa", "en", "Pathway Alignment", "Human beta", "LLM beta"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for domain, locale, facet, xlabel, ylabel in cases:
                with self.subTest(domain=domain, locale=locale):
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter("always")
                        kit.apply_domain_style(domain, locale)
                        fig, ax = plt.subplots(figsize=(kit.SLOT_WIDTHS_IN["double_col"], 3.8))
                        kit.style_open_axes(ax)
                        kit.add_panel_label(ax, "a", facet, domain=domain)
                        kit.plot_trajectory_band(
                            ax, [1, 2, 3], [0.2, 0.5, 0.8],
                            ci_low=[0.1, 0.4, 0.7], ci_high=[0.3, 0.6, 0.9], label=facet,
                        )
                        ax.set_xlabel(xlabel)
                        ax.set_ylabel(ylabel)
                        fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.99), ncol=1, frameon=False)
                        png_out = kit.export_figure(fig, tmp_path / f"{domain}.png", dpi=200)
                        pdf_out = kit.export_figure(fig, tmp_path / f"{domain}.pdf")
                        plt.close(fig)

                    glyph_warnings = [str(w.message) for w in caught if "missing from font" in str(w.message).lower()]
                    self.assertFalse(glyph_warnings, f"Missing glyphs for {domain}/{locale}: {glyph_warnings}")
                    self.assertEqual(auditor.lint_png_file(png_out, min_width=900), [])
                    self.assertEqual(auditor.lint_pdf_file(pdf_out), [])


if __name__ == "__main__":
    unittest.main()
