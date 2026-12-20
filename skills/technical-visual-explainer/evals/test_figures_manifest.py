"""Tests for `.paper/figures.yml` manifest visual & palette auditor."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS))

from audit_figures_manifest import audit_manifest  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _valid_svg(font_px: int = 12, width: int = 504, height: int = 200) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">'
        f'<rect x="10" y="10" width="120" height="40" fill="#eef2f6"/>'
        f'<text x="20" y="34" font-size="{font_px}">Sample Node</text>'
        f"</svg>\n"
    )


class FiguresManifestTests(unittest.TestCase):
    def test_valid_manifest_with_embedded_sentinel_passes_and_skips_sentinel(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".paper").mkdir()
            (root / "figures").mkdir()
            svg = root / "figures" / "fig1.svg"
            svg.write_text(_valid_svg(font_px=12), encoding="utf-8")
            sha = _sha256(svg)
            manifest = root / ".paper" / "figures.yml"
            manifest.write_text(
                "figures:\n"
                "  - id: Fig1\n"
                "    file: figures/fig1.svg\n"
                f"    figure_sha256: {sha}\n"
                "    print_width_in: 7\n"
                '    palette: ["#1F4E79", "#E69F00", "#009E73"]\n'
                "  - id: Fig2\n"
                "    file: embedded-in-manuscript\n",
                encoding="utf-8",
            )
            payload, code = audit_manifest(manifest)
            self.assertEqual(code, 0, payload)
            self.assertEqual(payload["status"], "PASS")
            self.assertEqual(payload["checked"], 1)
            by_id = {f["id"]: f for f in payload["figures"]}
            self.assertEqual(by_id["Fig1"]["status"], "PASS")
            self.assertTrue(by_id["Fig1"]["sha256_match"])
            self.assertEqual(by_id["Fig2"]["status"], "SKIPPED")

    def test_all_embedded_returns_no_checks_exit_1(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".paper").mkdir()
            manifest = root / ".paper" / "figures.yml"
            manifest.write_text("figures:\n  - id: F1\n    file: embedded-in-manuscript\n", encoding="utf-8")
            payload, code = audit_manifest(manifest)
            self.assertEqual(code, 1)
            self.assertEqual(payload["status"], "NO_CHECKS")
            self.assertEqual(payload["checked"], 0)

    def test_hash_mismatch_is_error_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".paper").mkdir()
            (root / "figures").mkdir()
            svg = root / "figures" / "fig1.svg"
            svg.write_text(_valid_svg(), encoding="utf-8")
            manifest = root / ".paper" / "figures.yml"
            manifest.write_text(
                "figures:\n"
                "  - id: Fig1\n"
                "    file: figures/fig1.svg\n"
                f'    figure_sha256: "{"0" * 64}"\n',
                encoding="utf-8",
            )
            payload, code = audit_manifest(manifest)
            self.assertEqual(code, 2)
            self.assertEqual(payload["status"], "ERROR")
            self.assertTrue(any("FIG_HASH_MISMATCH" in e for e in payload["figures"][0]["errors"]))

    def test_micro_font_and_tritan_palette_fail_with_exit_1(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".paper").mkdir()
            (root / "figures").mkdir()
            svg = root / "figures" / "small.svg"
            # Wide viewBox (1400 px) printed at 7 in (504 pt) -> 10 px renders at 3.6 pt < 6 pt
            svg.write_text(_valid_svg(font_px=10, width=1400, height=400), encoding="utf-8")
            manifest = root / ".paper" / "figures.yml"
            manifest.write_text(
                "figures:\n"
                "  - id: FigSmall\n"
                "    file: figures/small.svg\n"
                "    print_width_in: 7\n"
                '    palette: ["#2F7F6F", "#2F6FB6"]\n',
                encoding="utf-8",
            )
            payload, code = audit_manifest(manifest)
            self.assertEqual(code, 1)
            self.assertEqual(payload["status"], "FINDINGS")
            codes = {f["code"] for f in payload["figures"][0]["findings"]}
            self.assertIn("FIG012", codes)
            self.assertIn("PAL001", codes)

    def test_unsafe_paths_and_windows_junction_rejected_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".paper").mkdir()
            manifest = root / ".paper" / "figures.yml"
            for bad in ("../outside.svg", "C:/Windows/win.ini", "figures\\a.svg", "figures/CON.svg", "figures/a.svg."):
                manifest.write_text(f"figures:\n  - id: Bad\n    file: {json.dumps(bad)}\n", encoding="utf-8")
                payload, code = audit_manifest(manifest)
                self.assertEqual(code, 2, f"expected exit 2 for {bad!r}: {payload}")
                self.assertEqual(payload["status"], "ERROR")

            if os.name == "nt":
                outside = Path(td) / "outside_dir"
                outside.mkdir()
                (outside / "ext.svg").write_text(_valid_svg(), encoding="utf-8")
                junc = root / "linked_figs"
                proc = subprocess.run(["cmd", "/c", "mklink", "/J", str(junc), str(outside)], capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                manifest.write_text("figures:\n  - id: Link\n    file: linked_figs/ext.svg\n", encoding="utf-8")
                payload, code = audit_manifest(manifest)
                self.assertEqual(code, 2, payload)
                self.assertEqual(payload["status"], "ERROR")

    def test_unsupported_suffix_without_hash_returns_no_checks_exit_1(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".paper").mkdir()
            (root / "figures").mkdir()
            tif = root / "figures" / "fig1.tif"
            tif.write_bytes(b"II*\x00synthetic-tiff")
            manifest = root / ".paper" / "figures.yml"
            manifest.write_text(
                "figures:\n  - id: FigTif\n    file: figures/fig1.tif\n",
                encoding="utf-8",
            )
            payload, code = audit_manifest(manifest)
            self.assertEqual(code, 1, payload)
            self.assertEqual(payload["status"], "NO_CHECKS")
            self.assertEqual(payload["checked"], 0)
            self.assertEqual(payload["figures"][0]["status"], "SKIPPED")

    def test_unsupported_suffix_with_matching_sha256_passes_exit_0(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".paper").mkdir()
            (root / "figures").mkdir()
            tif = root / "figures" / "fig1.tif"
            tif.write_bytes(b"II*\x00synthetic-tiff")
            sha = _sha256(tif)
            manifest = root / ".paper" / "figures.yml"
            manifest.write_text(
                f"figures:\n  - id: FigTif\n    file: figures/fig1.tif\n    figure_sha256: {sha}\n",
                encoding="utf-8",
            )
            payload, code = audit_manifest(manifest)
            self.assertEqual(code, 0, payload)
            self.assertEqual(payload["status"], "PASS")
            self.assertEqual(payload["checked"], 1)
            self.assertEqual(payload["figures"][0]["status"], "PASS")
            self.assertTrue(payload["figures"][0]["sha256_match"])


if __name__ == "__main__":
    unittest.main()
