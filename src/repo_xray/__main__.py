"""Allow `python3 -m repo_xray` execution."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
