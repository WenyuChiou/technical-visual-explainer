import base64
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock
from urllib.parse import quote

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_ROOT / "scripts"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


palette = _load_module("check_palette", SCRIPTS_DIR / "check_palette.py")
auditor = _load_module("audit_paper_figure_diagrams", SCRIPTS_DIR / "audit_paper_figure.py")

TEA_FAMILY = ["#566C73", "#897D55", "#7D6C46", "#707C74"]
SAFE_FOUR = ["#666666", "#3366CC", "#CB6B0B", "#33995E"]


def _model(cells: str) -> str:
    return ('<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            f"{cells}</root></mxGraphModel>")


def _vertex(cid: str, x: float, width: float, label: str = "", style: str = "", parent: str = "1") -> str:
    return (f'<mxCell id="{cid}" value="{label}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="0" width="{width}" height="100" as="geometry"/></mxCell>')


def _drawio(cells: str, compressed: bool = False) -> str:
    model = _model(cells)
    if compressed:
        packer = zlib.compressobj(9, zlib.DEFLATED, -15)
        packed = packer.compress(quote(model, safe="").encode("utf-8")) + packer.flush()
        body = base64.b64encode(packed).decode("ascii")
    else:
        body = model
    return f'<mxfile><diagram name="Fig">{body}</diagram></mxfile>'


def _wide_figure(font_px: float, compressed: bool = False) -> str:
    """A 2730-px-wide drawing, like a full-page framework figure, with one label at font_px."""
    return _drawio(_vertex("a", 0, 100) + _vertex("b", 2630, 100)
                   + _vertex("t", 500, 400, "my group", f"text;fontSize={font_px:g};"), compressed)


class PaletteCheckTests(unittest.TestCase):
    def test_tea_family_fails_and_names_close_pairs(self):
        report = palette.check_palette(TEA_FAMILY)
        self.assertEqual(report["status"], "FAIL")
        self.assertLess(report["worst"]["normal"], 10)
        self.assertTrue(any("normal" in p["fails"] for p in report["pairs"]))

    def test_distinct_four_role_palette_passes(self):
        report = palette.check_palette(SAFE_FOUR)
        self.assertEqual(report["status"], "PASS", report["worst"])

    def test_orange_and_green_at_equal_lightness_fail_for_red_green_color_blindness(self):
        report = palette.check_palette(["#C9740A", "#4E9A3E"])
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(sorted(report["pairs"][0]["fails"]), ["deutan", "protan"])

    def test_bad_input_is_an_error_not_a_pass(self):
        with self.assertRaises(ValueError):
            palette.check_palette(["#12345", "#000000"])
        with self.assertRaises(ValueError):
            palette.check_palette(["#000000"])

    def test_cli_exit_codes(self):
        script = str(SCRIPTS_DIR / "check_palette.py")
        fail = subprocess.run([sys.executable, script, ",".join(TEA_FAMILY)], capture_output=True, text=True, timeout=30)
        ok = subprocess.run([sys.executable, script, ",".join(SAFE_FOUR), "--json"],
                            capture_output=True, text=True, timeout=30)
        bad = subprocess.run([sys.executable, script, "#12"], capture_output=True, text=True, timeout=30)
        self.assertEqual((fail.returncode, ok.returncode, bad.returncode), (1, 0, 2))
        self.assertEqual(json.loads(ok.stdout)["status"], "PASS")


class DrawioPrintSizeTests(unittest.TestCase):
    def _lint(self, text: str, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "figure.drawio"
            path.write_text(text, encoding="utf-8")
            return auditor.lint_drawio_file(path, **kwargs)

    def test_full_page_figure_with_28px_text_prints_below_6pt_at_7_inches(self):
        hits = self._lint(_wide_figure(28))
        self.assertEqual([h["code"] for h in hits], ["FIG012"])
        self.assertIn("5.2 pt", hits[0]["message"])
        self.assertIn("2730-px", hits[0]["message"])

    def test_large_enough_text_passes_at_7_inches_but_not_in_one_column(self):
        self.assertEqual(self._lint(_wide_figure(40)), [])
        hits = self._lint(_wide_figure(40), print_width_in=3.5)
        self.assertEqual([h["code"] for h in hits], ["FIG012"])

    def test_compressed_page_is_read(self):
        self.assertEqual([h["code"] for h in self._lint(_wide_figure(28, compressed=True))], ["FIG012"])

    def test_child_of_a_group_uses_absolute_position(self):
        cells = (_vertex("a", 0, 100) + _vertex("g", 1000, 100)
                 + _vertex("c", 900, 100, "inside", "text;fontSize=20;", parent="g"))
        hits = self._lint(_drawio(cells))
        self.assertTrue(hits)
        self.assertIn("2000-px", hits[0]["message"])

    def test_quarter_turned_label_spans_its_height(self):
        cells = (_vertex("a", 0, 100) + _vertex("b", 2630, 100)
                 + _vertex("v", 2500, 400, "seen by the model", "text;rotation=-90;fontSize=40;"))
        self.assertEqual(self._lint(_drawio(cells)), [])

    def test_inline_html_font_size_is_used(self):
        label = "&lt;span style=&quot;font-size: 10px&quot;&gt;tiny&lt;/span&gt;"
        cells = _vertex("a", 0, 100) + _vertex("b", 2630, 100) + _vertex("t", 0, 500, label, "text;html=1;fontSize=40;")
        hits = self._lint(_drawio(cells))
        self.assertEqual([h["code"] for h in hits], ["FIG012"])
        self.assertIn("'tiny'", hits[0]["message"])

    def test_non_numeric_coordinates_do_not_crash(self):
        cells = (_vertex("a", 0, 100) + _vertex("b", 2630, 100)
                 + '<mxCell id="t" value="odd" style="text;fontSize=28;" vertex="1" parent="1">'
                 '<mxGeometry x="a" y="?" width="400" height="100" as="geometry"/></mxCell>')
        self.assertEqual([h["code"] for h in self._lint(_drawio(cells))], ["FIG012"])

    def test_file_without_pages_is_skipped_not_passed(self):
        for text in ("<mxfile/>", "<mxfile><diagram></diagram></mxfile>"):
            with self.subTest(text=text):
                skipped: list[str] = []
                self.assertEqual(self._lint(text, skipped=skipped), [])
                self.assertEqual(len(skipped), 1)

    def test_unreadable_file_is_a_finding(self):
        hits = self._lint("<mxfile><diagram>not base64 at all</diagram></mxfile>")
        self.assertEqual([h["code"] for h in hits], ["FIG012"])
        self.assertIn("unreadable", hits[0]["message"])


class PdfPrintSizeTests(unittest.TestCase):
    def test_print_target_defaults_to_own_width_capped_at_7_inches(self):
        self.assertEqual(auditor._print_target_pt(1966.0, None), 504.0)
        self.assertEqual(auditor._print_target_pt(300.0, None), 300.0)
        self.assertEqual(auditor._print_target_pt(300.0, 3.5), 252.0)

    def test_missing_pymupdf_is_reported_as_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "figure.pdf"
            pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")
            skipped: list[str] = []
            with mock.patch.dict(sys.modules, {"pymupdf": None}):
                self.assertEqual(auditor.lint_pdf_file(pdf, skipped=skipped), [])
            self.assertEqual(len(skipped), 1)
            self.assertIn("PyMuPDF", skipped[0])

    def test_wide_pdf_page_is_judged_at_print_width(self):
        try:
            import pymupdf
        except ImportError:
            self.skipTest("PyMuPDF is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "figure.pdf"
            doc = pymupdf.open()
            page = doc.new_page(width=1966, height=756)
            page.insert_text((50, 100), "my group", fontsize=20)
            page.insert_text((50, 300), "Observe", fontsize=30)
            doc.save(str(pdf))
            doc.close()
            hits = auditor.lint_pdf_file(pdf)
            self.assertEqual([h["code"] for h in hits], ["FIG012"])
            self.assertIn("'my group'", hits[0]["message"])
            self.assertEqual(auditor.lint_pdf_file(pdf, min_pt=5.0), [])


class AuditCliTests(unittest.TestCase):
    def test_cli_reports_drawio_findings_and_skipped_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            fig = Path(tmp) / "figure.drawio"
            fig.write_text(_wide_figure(28), encoding="utf-8")
            other = Path(tmp) / "notes.txt"
            other.write_text("x", encoding="utf-8")
            res = subprocess.run([sys.executable, str(SCRIPTS_DIR / "audit_paper_figure.py"), "--json", str(fig), str(other)],
                                 capture_output=True, text=True, timeout=30)
            out = json.loads(res.stdout)
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertEqual([f["code"] for f in out["findings"]], ["FIG012"])
            self.assertEqual(len(out["skipped"]), 1)
            wide = subprocess.run([sys.executable, str(SCRIPTS_DIR / "audit_paper_figure.py"), "--print-width", "14",
                                   str(fig)], capture_output=True, text=True, timeout=30)
            self.assertEqual(wide.returncode, 0, wide.stdout)


if __name__ == "__main__":
    unittest.main()
