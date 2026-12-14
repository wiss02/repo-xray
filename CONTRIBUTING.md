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
