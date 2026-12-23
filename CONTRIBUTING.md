# Contributing to repo-xray

Contributions, bug reports, and ideas are very welcome!

## Development Setup

`repo-xray` uses only the Python 3.10+ standard library (zero runtime dependencies):

```bash
git clone https://github.com/wiss02/repo-xray.git
cd repo-xray
python3 -m unittest discover -s tests -v
```

## Guidelines

- Keep runtime dependencies at **zero** (Python stdlib only).
- Add unit tests in `tests/test_repo_xray.py` for new analyzers, languages, or renderers.
- Make sure `python3 -m unittest discover -s tests -v` passes before opening a PR.

## Review workflow

Keep changes focused, describe the reason for each change, and include tests covering skipped files, malformed input, report privacy and CLI exit codes when relevant. Use synthetic credentials rather than live keys in test fixtures; the secret scanner now inspects test files. Follow [SECURITY.md](SECURITY.md) for sensitive reports.
