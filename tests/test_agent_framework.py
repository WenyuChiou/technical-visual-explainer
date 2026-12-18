"""The example agent framework figure builds in both languages, uses only bundled icons, and prints at 6 pt or more."""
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


figure = _load("make_agent_framework", EXAMPLES / "make_agent_framework.py")
auditor = _load("audit_paper_figure", SCRIPTS / "audit_paper_figure.py")


class AgentFrameworkTests(unittest.TestCase):
    def test_figure_uses_only_bundled_icons(self):
        used = []
        original = figure.Svg.icon

        def record(svg, name, *args):
            used.append(name)
            return original(svg, name, *args)

        figure.Svg.icon = record
        try:
            for lang in figure.TEXT:
                figure.build(lang)
        finally:
            figure.Svg.icon = original
        icon_dir = ROOT / "skills" / "technical-visual-explainer" / "assets" / "icons" / "agent-workflow"
        self.assertTrue(used)
        self.assertLessEqual(set(used), {p.stem for p in icon_dir.glob("*.png")})

    def test_both_languages_have_the_same_keys_and_print_at_6pt(self):
        self.assertEqual(set(figure.TEXT["en"]), set(figure.TEXT["zh-TW"]))
        with tempfile.TemporaryDirectory() as tmp:
            for lang in figure.TEXT:
                with self.subTest(lang=lang):
                    path = Path(tmp) / f"agent_{lang}.svg"
                    self.assertEqual(figure.main(["x", lang, str(path)]), 0)
                    self.assertEqual(auditor.lint_svg_file(path, min_pt=6.0, print_width_in=7.0), [])

    def test_unknown_language_is_refused(self):
        self.assertEqual(figure.main(["x", "fr", "out.svg"]), 2)


if __name__ == "__main__":
    unittest.main()
