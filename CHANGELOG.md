# Changelog

## Unreleased

- Prune ignored directories, refuse symlinks and bounded-read regular files.
- Expose skipped entries and add strict incomplete-scan exit status.
- Scan tests for secret patterns and omit absolute root path from CLI JSON and HTML.
- Clarify heuristic scores and safe handling of generated context.

## [1.0.0] - 2026-12-14

### Added
- `repo-xray scan` command: language breakdown, health score (0–100), complexity hotspots, manifest detection, and hardcoded secret scanner (`--json`, `--fail-on-secrets`).
- `repo-xray map` command: generates a compact `REPO_MAP.md` with Mermaid architecture diagram and AST/regex symbol index tailored for Codex, Claude Code, Cursor, and Gemini CLI.
- `repo-xray report` command: generates a self-contained offline dark-mode HTML visual dashboard.
- Installable `pyproject.toml` package with zero external dependencies and automated CI across Python 3.10–3.12.
