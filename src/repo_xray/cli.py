"""Command-line interface for repo-xray."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import List, Optional

from . import __version__
from .analyzer import scan_repository
from .renderers import render_html_dashboard, render_repo_map_markdown


def cmd_scan(args: argparse.Namespace) -> int:
    report = scan_repository(Path(args.path), max_file_bytes=args.max_file_bytes)
    incomplete = any(report.skipped.get(k, 0) for k in ("unreadable", "oversize", "non_utf8", "symlink", "non_regular"))
    exit_code = 1 if args.fail_on_secrets and report.secrets else (2 if args.fail_on_incomplete and incomplete else 0)
    if args.json:
        payload = asdict(report)
        payload.pop("files", None)
        payload.pop("root_path", None)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return exit_code

    print(f"repo-xray scan: {report.root_name}")
    print(f"  Files: {report.total_files} | Lines: {report.total_lines:,} | Health: {report.health_score}/100")
    print(
        f"  Checks: README={'OK' if report.has_readme else 'MISSING'} | "
        f"LICENSE={'OK' if report.has_license else 'MISSING'} | "
        f"Tests={'OK' if report.has_tests else 'MISSING'} | "
        f"CI={'OK' if report.has_ci else 'MISSING'}"
    )

    if report.languages:
        print("\nTop Languages:")
        for lang, stats in list(report.languages.items())[:8]:
            print(f"  - {lang:<12} {stats['files']:>4} files | {stats['lines']:>7,} lines")

    if report.largest_files:
        print("\nLargest Files:")
        for f in report.largest_files[:5]:
            print(f"  - {f.path} ({f.lines:,} lines, {f.language})")

    if report.secrets:
        print(f"\nSecurity Alerts ({len(report.secrets)}):")
        for s in report.secrets:
            print(f"  [CRITICAL] {s.kind} -> {s.file}:{s.line}")
    else:
        print("\nSecurity: 0 hardcoded secrets detected.")

    if report.skipped:
        print("\nSkipped: " + ", ".join(f"{k}={v}" for k, v in report.skipped.items()))
    return exit_code


def cmd_map(args: argparse.Namespace) -> int:
    report = scan_repository(Path(args.path))
    md = render_repo_map_markdown(report, max_symbol_files=args.max_files)
    if args.output:
        out = Path(args.output)
        out.write_text(md, encoding="utf-8")
        print(f"Wrote AI context map to {out.resolve()}")
    else:
        print(md)
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    report = scan_repository(Path(args.path))
    html_doc = render_html_dashboard(report)
    out = Path(args.output)
    out.write_text(html_doc, encoding="utf-8")
    print(f"Wrote offline HTML dashboard to {out.resolve()} (Health: {report.health_score}/100)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-xray",
        description="Zero-dependency repository X-ray: AI context maps (REPO_MAP.md), Mermaid graphs, secret scanning, and HTML dashboards.",
    )
    parser.add_argument("--version", action="version", version=f"repo-xray {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan a repository and print metrics, hotspots, and secret alerts")
    p_scan.add_argument("path", nargs="?", default=".", help="Path to repository (default: current directory)")
    p_scan.add_argument("--json", action="store_true", help="Output scan report as JSON")
    p_scan.add_argument("--fail-on-secrets", action="store_true", help="Exit with code 1 if hardcoded secrets are found")
    p_scan.add_argument("--max-file-bytes", type=int, default=1_500_000, help="Maximum bytes read per file")
    p_scan.add_argument("--fail-on-incomplete", action="store_true", help="Exit 2 if potentially inspectable files were skipped")
    p_scan.set_defaults(func=cmd_scan)

    p_map = sub.add_parser("map", help="Generate a token-efficient REPO_MAP.md + Mermaid graph for Codex/AI agents")
    p_map.add_argument("path", nargs="?", default=".", help="Path to repository (default: current directory)")
    p_map.add_argument("-o", "--output", help="Write Markdown output to file (prints to stdout if omitted)")
    p_map.add_argument("--max-files", type=int, default=25, help="Max symbol files to include (default: 25)")
    p_map.set_defaults(func=cmd_map)

    p_report = sub.add_parser("report", help="Generate an offline interactive HTML dashboard")
    p_report.add_argument("path", nargs="?", default=".", help="Path to repository (default: current directory)")
    p_report.add_argument("-o", "--output", default="repo-xray-report.html", help="Output HTML path")
    p_report.set_defaults(func=cmd_report)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
