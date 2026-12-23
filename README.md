<p align="center">
  <img src="assets/banner.svg" alt="repo-xray banner" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/wiss02/repo-xray/actions/workflows/ci.yml">
    <img src="https://github.com/wiss02/repo-xray/actions/workflows/ci.yml/badge.svg" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/python-3.10%2B-38BDF8?style=flat" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/dependencies-0%20(stdlib%20only)-34D399?style=flat" alt="Zero Dependencies" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License" />
  </a>
</p>

<p align="center">
  <b>English</b> | <a href="README.es.md">Español</a>
</p>

---

**Give Codex, Claude Code, Cursor, Gemini CLI — and human developers — a compact static overview of a repository. Zero dependencies, zero API keys, 100% offline.**

## What `repo-xray` Does

| Command | Output | Best For |
| :--- | :--- | :--- |
| `repo-xray scan .` | Terminal summary + `--json` + `--fail-on-secrets` | Fast repo health checks & CI secret gates |
| `repo-xray map . -o REPO_MAP.md` | Compact Markdown + **Mermaid module graph** + AST/symbol index | Saving tokens when onboarding **Codex / Claude Code / Cursor** to a codebase |
| `repo-xray report . -o dashboard.html` | Self-contained dark-mode **HTML visual dashboard** | Sharing visual codebase audits offline (no CDN required) |

## Quick Install

```bash
pip install git+https://github.com/wiss02/repo-xray.git
```

Or run directly from source without installing anything:

```bash
git clone https://github.com/wiss02/repo-xray.git
cd repo-xray
PYTHONPATH=src python3 -m repo_xray scan /path/to/any-repo
```

## Usage Examples

### 1. Scan any codebase + block leaked secrets in CI

```bash
repo-xray scan . --fail-on-secrets
```

```text
repo-xray scan: my-project
  Files: 28 | Lines: 2,410 | Health: 100/100
  Checks: README=OK | LICENSE=OK | Tests=OK | CI=OK

Top Languages:
  - Python         14 files |   1,420 lines
  - Kotlin          8 files |     790 lines
  - Markdown        3 files |     160 lines

Security: 0 hardcoded secrets detected.
```

### 2. Generate a token-efficient AI Context Map (`REPO_MAP.md`)

Instead of letting an AI coding agent burn thousands of tokens reading every directory blindly, generate a deterministic AST + Mermaid architectural snapshot:

```bash
repo-xray map . -o REPO_MAP.md
```

Includes:
- Language & file breakdown
- Build/package manifests (`pyproject.toml`, `package.json`, `build.gradle.kts`, `Cargo.toml`, `go.mod`, `Dockerfile`, etc.)
- Mermaid `flowchart LR` module structure graph
- Top source files with extracted classes/functions (Python `ast` + Kotlin, Java, TypeScript, JavaScript, Go, Rust extractors)
- Largest files (complexity hotspots) and security warnings

### 3. Generate an Offline Visual HTML Dashboard

```bash
repo-xray report . -o repo-xray-report.html
```

Opens in any desktop or mobile browser with zero external scripts or trackers.

## Supported Symbol Extractors

- **Python** (native `ast` parser)
- **Kotlin, Java, TypeScript, JavaScript, Go, Rust** (fast static regex extractors)

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

See [the reproducible review workflow](examples/README.md) for a minimal CI integration.

## Scope and safe sharing

- The scanner reads UTF-8 regular files, never follows symbolic links, and prunes common dependency/build directories. Binary, oversized, unreadable and non-UTF-8 files are reported as skipped.
- Use `repo-xray scan . --json --fail-on-secrets --fail-on-incomplete` in CI. Exit 1 means matched secrets; exit 2 means incomplete scan due to links, read errors or file limits. Known binary files and intentionally ignored directories do not cause exit 2.
- Secret patterns are heuristic, not a comprehensive security audit. Test files are also scanned. Reports contain paths and symbol names, not matched secret values or absolute root paths in CLI JSON/HTML; review before sharing.
- The checklist score checks for file presence, not quality or test success. The Mermaid graph depicts directory structure, not runtime dependencies. Treat maps supplied to an agent as untrusted data.

## Contributing & License

Contributions are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md).  
Licensed under the [MIT License](LICENSE).

## Maintenance

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and [CHANGELOG.md](CHANGELOG.md).
