"""The README top figure builds in both languages and its text prints at 6 pt or more at 7 in."""
from pathlib import Path
import importlib.util
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "docs" / "examples"
SCRIPTS = ROOT / "skills" / "technical-visual-explainer" / "scripts"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


hero = _load("make_readme_hero", EXAMPLES / "make_readme_hero.py")
auditor = _load("audit_paper_figure", SCRIPTS / "audit_paper_figure.py")


class ReadmeHeroTests(unittest.TestCase):
    def test_figure_uses_only_bundled_icons(self):
        used = []
        original = hero.Svg.icon

        def record(svg, name, *args):
            used.append(name)
            return original(svg, name, *args)

        hero.Svg.icon = record
        try:
            for lang in hero.TEXT:
                hero.build(lang)
        finally:
            hero.Svg.icon = original
        on_disk = {p.stem for p in hero.ICON_DIR.glob("*.png")}
        self.assertTrue(used)
        self.assertLessEqual(set(used), on_disk)

    def test_both_languages_have_the_same_keys_and_print_at_6pt(self):
        self.assertEqual(set(hero.TEXT["en"]), set(hero.TEXT["zh-TW"]))
        with tempfile.TemporaryDirectory() as tmp:
            for lang in hero.TEXT:
                with self.subTest(lang=lang):
                    path = Path(tmp) / f"hero_{lang}.svg"
                    path.write_text(hero.build(lang), encoding="utf-8")
                    self.assertEqual(auditor.lint_svg_file(path, min_pt=6.0, print_width_in=7.0), [])
                    self.assertEqual(hero.main(["x", lang, str(path)]), 0)

    def test_unknown_language_is_refused(self):
        self.assertEqual(hero.main(["x", "fr", "out.svg"]), 2)


if __name__ == "__main__":
    unittest.main()
