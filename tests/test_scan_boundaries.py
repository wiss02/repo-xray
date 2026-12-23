import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parent.parent / "src"))

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from repo_xray.analyzer import scan_repository
from repo_xray.cli import main
from repo_xray.renderers import render_html_dashboard, render_repo_map_markdown


class ScanBoundaries(unittest.TestCase):
    def test_skips_link_without_reading_external_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "project"
            root.mkdir()
            external = base / "outside.txt"
            external.write_text("sk-" + "x" * 30)
            try:
                (root / "link.txt").symlink_to(external)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            report = scan_repository(root)
            self.assertEqual(report.total_files, 0)
            self.assertEqual(report.skipped["symlink"], 1)
            self.assertFalse(report.secrets)
            self.assertEqual(main(["scan", str(root), "--fail-on-incomplete"]), 2)

    def test_limits_and_test_files_are_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            (root / "tests" / "test_login.py").write_text("api = 'sk-" + "x" * 30 + "'")
            (root / "large.txt").write_bytes(b"a" * 1000)
            (root / "bad.txt").write_bytes(b"\xff")
            report = scan_repository(root, 100)
            self.assertEqual(len(report.secrets), 1)
            self.assertEqual(report.skipped, {"non_utf8": 1, "oversize": 1})

    def test_cli_shareable_json_and_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("def hello(): pass")
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                self.assertEqual(main(["scan", str(root), "--json"]), 0)
            payload = json.loads(stream.getvalue())
            self.assertNotIn("root_path", payload)
            self.assertNotIn(str(root), render_html_dashboard(scan_repository(root)))

    def test_markdown_paths_cannot_break_code_fences(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad = root / "bad```name.py"
            bad.write_text("def hi(): pass")
            markdown = render_repo_map_markdown(scan_repository(root))
            self.assertNotIn("bad```name.py", markdown)
            self.assertIn("bad&#96;&#96;&#96;name.py", markdown)
