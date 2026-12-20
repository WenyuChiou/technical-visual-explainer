"""Portable package and documentation checks; these do not inspect images."""
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import hashlib
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "technical-visual-explainer"


def local_links(path):
    text = path.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)]+)\)", text):
        url = urlsplit(target.strip().split(' "', 1)[0])
        if not url.scheme and not url.netloc and url.path:
            yield unquote(url.path)


class PackageTests(unittest.TestCase):
    def test_skill_source_hash_inventory_matches_files(self):
        inventory = json.loads(
            (ROOT / "docs/design/skill-source-hashes.json").read_text(encoding="utf-8")
        )
        expected_files = {
            path.relative_to(SKILL).as_posix()
            for path in SKILL.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
        }
        listed_files = {row["file"] for row in inventory}
        self.assertEqual(listed_files, expected_files)
        for row in inventory:
            source = SKILL / row["file"]
            with self.subTest(file=row["file"]):
                self.assertTrue(source.is_file())
                self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                                 row["sha256"])

    def test_bundled_icons_are_large_transparent_pngs_listed_in_the_guide(self):
        folder = SKILL / "assets/icons/agent-workflow"
        icons = sorted(folder.glob("*.png"))
        self.assertTrue(icons)
        for icon in icons:
            with self.subTest(icon=icon.name):
                head = icon.read_bytes()[:26]
                self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
                width, height = int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
                self.assertEqual((width, height), (512, 512))
                self.assertEqual(head[25], 6, "color type 6 is RGBA, so the background can be transparent")
        guide = (SKILL / "references/icon-sets.md").read_text(encoding="utf-8")
        listed = set(re.findall(r"^\| `([a-z-]+\.png)` \|", guide, flags=re.M))
        self.assertEqual(listed, {icon.name for icon in icons})

    def test_repository_document_links_resolve(self):
        for doc in ROOT.rglob("*.md"):
            if ".git" in doc.parts:
                continue
            for link in local_links(doc):
                with self.subTest(document=doc.relative_to(ROOT), link=link):
                    target = (doc.parent / link).resolve()
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertTrue(target.exists())

    def test_skill_stands_alone_after_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "technical-visual-explainer"
            shutil.copytree(SKILL, destination,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            self.assertTrue((destination / "SKILL.md").is_file())
            self.assertTrue((destination / "agents/openai.yaml").is_file())
            self.assertTrue((destination / "assets/publication_clean.mplstyle").is_file())
            for doc in destination.rglob("*.md"):
                for link in local_links(doc):
                    target = (doc.parent / link).resolve()
                    self.assertTrue(target.is_relative_to(destination), str(target))
                    self.assertTrue(target.exists(), str(target))
            # The optional checkers must remain callable outside this repository.
            spec = Path(tmp) / "bad-connection.json"
            spec.write_text(json.dumps({"nodes": [{"id": "input"}],
                                        "edges": [{"source": "input", "target": "missing"}]}),
                            encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(destination / "scripts/check_graph.py"), str(spec)],
                cwd=tmp, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout)["findings"],
                             ["unknown endpoint: input -> missing"])
            bad_pdf = Path(tmp) / "type3.pdf"
            bad_pdf.write_bytes(b"%PDF-1.4\n1 0 obj << /Type /Font /Subtype /Type3 >> endobj\n")
            audit_res = subprocess.run(
                [sys.executable, str(destination / "scripts/audit_paper_figure.py"), "--json", str(bad_pdf)],
                cwd=tmp, capture_output=True, text=True, timeout=10)
            self.assertEqual(audit_res.returncode, 1, audit_res.stderr)
            self.assertEqual([f["code"] for f in json.loads(audit_res.stdout)["findings"]], ["FIG010"])
            fig_manifest = Path(tmp) / "figures.yml"
            fig_manifest.write_text("figures:\n  - id: F1\n    file: embedded-in-manuscript\n", encoding="utf-8")
            mf_res = subprocess.run(
                [sys.executable, str(destination / "scripts/audit_figures_manifest.py"), "--json", str(fig_manifest)],
                cwd=tmp, capture_output=True, text=True, timeout=10)
            self.assertEqual(mf_res.returncode, 1, mf_res.stderr)
            self.assertEqual(json.loads(mf_res.stdout)["status"], "NO_CHECKS")

    def test_installable_text_has_no_personal_absolute_paths(self):
        for path in SKILL.rglob("*"):
            if path.suffix not in {".md", ".py", ".yaml", ".mplstyle"}:
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=path.relative_to(SKILL)):
                self.assertNotRegex(text, r"(?i)[a-z]:[/\\](users|documents and settings)[/\\]")
                self.assertNotRegex(text, r"/(Users|home)/[A-Za-z0-9_.-]+/")

    def test_skill_frontmatter_valid_yaml(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        parts = text.split("---", 2)
        self.assertGreaterEqual(len(parts), 3, "SKILL.md must start with YAML frontmatter")
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        meta = yaml.safe_load(parts[1])
        self.assertIsInstance(meta, dict)
        self.assertEqual(meta.get("name"), "technical-visual-explainer")
        self.assertTrue(str(meta.get("description") or "").strip())


if __name__ == "__main__":
    unittest.main()
