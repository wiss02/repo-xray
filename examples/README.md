# Repeatable repository review

Run from a local clone with Python 3.10+:

```sh
python -m pip install .
repo-xray scan . --json --fail-on-secrets --fail-on-incomplete
repo-xray map . --max-files 10 -o /tmp/REPO_MAP.md
repo-xray report . -o /tmp/repo-xray-report.html
```

Review the generated Markdown before providing it as context to a coding agent. It is a summary, not a substitute for reading the changed source. Do not commit a report that reveals private filenames or source structure. A scan that skips files is not a complete review.

For a CI workflow, add a step after checking out a repository **and installing a trusted, reviewed version of repo-xray**:

```yaml
- name: Inspect repository
  run: repo-xray scan . --json --fail-on-secrets --fail-on-incomplete
```

Exit code 1 indicates matches; 2 indicates skipped potentially inspectable entries. Investigate both; do not interpret a zero exit code as proof of security. The recommended CI token only needs repository read access.
