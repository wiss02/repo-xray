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

**Give Codex, Claude Code, Cursor, Gemini CLI — and human developers — instant X-ray vision into any repository in under a second. Zero dependencies, zero API keys, 100% offline.**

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

## Contributing & License

Contributions are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md).  
Licensed under the [MIT License](LICENSE).
