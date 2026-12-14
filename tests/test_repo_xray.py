import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from repo_xray.analyzer import scan_repository  # noqa: E402
from repo_xray.cli import main  # noqa: E402
from repo_xray.renderers import render_html_dashboard, render_repo_map_markdown  # noqa: E402


class TestRepoXray(unittest.TestCase):
    def _create_sample_repo(self, root: Path, include_secret: bool = False) -> None:
        (root / "src").mkdir(parents=True)
        (root / "tests").mkdir(parents=True)
        (root / ".github" / "workflows").mkdir(parents=True)

        (root / "README.md").write_text("# Sample\n", encoding="utf-8")
        (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
        (root / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
        (root / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
        (root / "tests" / "test_app.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")

        secret_line = f'TOKEN = "{"AIza" + "B" * 35}"\n' if include_secret else ""
        (root / "src" / "app.py").write_text(
            f"{secret_line}"
            "class Service:\n"
            "    pass\n\n"
            "def run_job():\n"
            "    return 42\n",
            encoding="utf-8",
        )
        (root / "src" / "Main.kt").write_text(
            "class MainActivity\nfun greet() = Unit\n",
            encoding="utf-8",
        )

    def test_scan_clean_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_repo(root, include_secret=False)
            report = scan_repository(root)

            self.assertEqual(report.health_score, 100)
            self.assertTrue(report.has_readme)
            self.assertTrue(report.has_license)
            self.assertTrue(report.has_tests)
            self.assertTrue(report.has_ci)
            self.assertEqual(report.secrets, [])
            self.assertIn("Python", report.languages)
            self.assertIn("Kotlin", report.languages)

            app_file = next(f for f in report.files if f.path == "src/app.py")
            self.assertIn("class Service", app_file.symbols)
            self.assertIn("def run_job()", app_file.symbols)

    def test_secret_detection_and_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_repo(root, include_secret=True)
            report = scan_repository(root)

            self.assertEqual(len(report.secrets), 1)
            self.assertLess(report.health_score, 90)
            exit_code = main(["scan", str(root), "--fail-on-secrets"])
            self.assertEqual(exit_code, 1)

    def test_render_map_and_html_dashboard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_repo(root, include_secret=False)
            report = scan_repository(root)

            md = render_repo_map_markdown(report)
            self.assertIn("```mermaid", md)
            self.assertIn("flowchart LR", md)
            self.assertIn("class Service", md)

            html_doc = render_html_dashboard(report)
            self.assertIn("<!DOCTYPE html>", html_doc)
            self.assertIn("100/100", html_doc)
            self.assertIn("src/app.py", html_doc)

    def test_cli_map_and_report_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            self._create_sample_repo(root)
            out_md = Path(tmp) / "REPO_MAP.md"
            out_html = Path(tmp) / "report.html"

            self.assertEqual(main(["map", str(root), "-o", str(out_md)]), 0)
            self.assertEqual(main(["report", str(root), "-o", str(out_html)]), 0)
            self.assertTrue(out_md.is_file())
            self.assertTrue(out_html.is_file())


if __name__ == "__main__":
    unittest.main()
