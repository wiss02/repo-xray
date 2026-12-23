"""Core static analysis, AST symbol extraction, and secret scanning."""

from __future__ import annotations

import ast
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".gradle",
    ".idea",
    ".vscode",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    "target",
    ".next",
    ".nuxt",
    ".mypy_cache",
    ".pytest_cache",
    "coverage",
}

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".pdf",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar",
    ".apk", ".aab", ".jar", ".class", ".so", ".dll", ".exe", ".dylib",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".mp3", ".mp4", ".wav", ".avi", ".mov", ".sqlite", ".db",
    ".jks", ".keystore", ".pyc", ".pyo",
}

EXTENSION_LANGUAGES: Dict[str, str] = {
    ".py": "Python",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".java": "Java",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".go": "Go",
    ".rs": "Rust",
    ".c": "C",
    ".h": "C/C++",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cs": "C#",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".dart": "Dart",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".sql": "SQL",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".xml": "XML",
    ".json": "JSON",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".toml": "TOML",
    ".md": "Markdown",
    ".svg": "SVG",
}

MANIFEST_FILES = {
    "pyproject.toml": "Python (pyproject.toml)",
    "requirements.txt": "Python (requirements.txt)",
    "package.json": "Node.js (package.json)",
    "Cargo.toml": "Rust (Cargo.toml)",
    "go.mod": "Go (go.mod)",
    "build.gradle.kts": "Gradle Kotlin DSL",
    "build.gradle": "Gradle Groovy",
    "pom.xml": "Maven (pom.xml)",
    "pubspec.yaml": "Flutter/Dart (pubspec.yaml)",
    "Dockerfile": "Docker",
    "docker-compose.yml": "Docker Compose",
    "compose.yaml": "Docker Compose",
}

SECRET_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("Google/Gemini API Key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("OpenAI-style Secret Key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Groq API Key", re.compile(r"\bgsk_[A-Za-z0-9]{20,}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}\b")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

SYMBOL_REGEXES: Dict[str, re.Pattern[str]] = {
    "Kotlin": re.compile(r"^\s*(?:public|private|internal|data|sealed|enum|open|abstract)?\s*(?:class|object|interface|fun)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    "Java": re.compile(r"^\s*(?:public|private|protected)?\s*(?:static|final|abstract)?\s*(?:class|interface|enum)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    "TypeScript": re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class|interface|type)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    "JavaScript": re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    "Go": re.compile(r"^\s*(?:func(?:\s*\([^)]*\))?|type)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    "Rust": re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?(?:fn|struct|enum|trait)\s+([A-Za-z_][A-Za-z0-9_]*)"),
}


@dataclass
class FileInsight:
    path: str
    language: str
    lines: int
    bytes_size: int
    symbols: List[str] = field(default_factory=list)


@dataclass
class SecretFinding:
    kind: str
    file: str
    line: int


@dataclass
class RepoReport:
    root_name: str
    root_path: str
    total_files: int
    total_lines: int
    total_bytes: int
    languages: Dict[str, Dict[str, int]]
    top_dirs: Dict[str, int]
    manifests: List[str]
    has_readme: bool
    has_license: bool
    has_tests: bool
    has_ci: bool
    health_score: int
    largest_files: List[FileInsight]
    files: List[FileInsight]
    secrets: List[SecretFinding]
    skipped: Dict[str, int] = field(default_factory=dict)


def _extract_python_symbols(text: str) -> List[str]:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    symbols: List[str] = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            symbols.append(f"class {node.name}")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            symbols.append(f"def {node.name}()")
    return symbols[:12]


def _extract_regex_symbols(language: str, text: str) -> List[str]:
    pattern = SYMBOL_REGEXES.get(language)
    if pattern is None:
        return []
    found: List[str] = []
    for line in text.splitlines():
        m = pattern.match(line)
        if m:
            sym = m.group(1)
            if sym not in found:
                found.append(sym)
        if len(found) >= 12:
            break
    return found


def scan_repository(target: Path, max_file_bytes: int = 1_500_000) -> RepoReport:
    root = target.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root}")

    if max_file_bytes <= 0:
        raise ValueError("max_file_bytes must be positive")
    skipped: Counter[str] = Counter()
    file_insights: List[FileInsight] = []
    lang_files: Counter[str] = Counter()
    lang_lines: Counter[str] = Counter()
    top_dirs: Counter[str] = Counter()
    manifests: List[str] = []
    secrets: List[SecretFinding] = []

    has_readme = False
    has_license = False
    has_tests = False
    has_ci = False

    total_lines = 0
    total_bytes = 0

    def walk_error(_error: OSError) -> None:
        skipped["unreadable"] += 1

    def walk_files():
        for directory, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
            base = Path(directory)
            kept = []
            for name in sorted(dirs):
                if name in SKIP_DIRS:
                    skipped["ignored_directory"] += 1
                elif (base / name).is_symlink():
                    skipped["symlink"] += 1
                else:
                    kept.append(name)
            dirs[:] = kept
            for name in sorted(names):
                yield base / name

    for path in walk_files():
        if path.is_symlink():
            skipped["symlink"] += 1
            continue
        if not path.is_file():
            skipped["non_regular"] += 1
            continue
        rel_parts = path.relative_to(root).parts

        rel_str = "/".join(rel_parts)
        lower_name = path.name.lower()

        if len(rel_parts) > 1:
            top_dirs[rel_parts[0]] += 1
        else:
            top_dirs["(root)"] += 1

        if lower_name.startswith("readme"):
            has_readme = True
        if lower_name.startswith("license") or lower_name.startswith("copying"):
            has_license = True
        if "test" in lower_name or any(p.lower() in {"test", "tests", "__tests__"} for p in rel_parts[:-1]):
            has_tests = True
        if rel_str.startswith(".github/workflows/") and path.suffix.lower() in {".yml", ".yaml"}:
            has_ci = True
        if path.name in MANIFEST_FILES:
            manifests.append(f"{rel_str} ({MANIFEST_FILES[path.name]})")

        if path.suffix.lower() in BINARY_EXTENSIONS:
            skipped["binary"] += 1
            continue

        try:
            size = path.stat().st_size
        except OSError:
            skipped["unreadable"] += 1
            continue

        if size > max_file_bytes:
            skipped["oversize"] += 1
            continue

        try:
            with path.open("rb") as stream:
                raw = stream.read(max_file_bytes + 1)
            if len(raw) > max_file_bytes:
                skipped["oversize"] += 1
                continue
            if b"\x00" in raw:
                skipped["binary"] += 1
                continue
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            skipped["non_utf8"] += 1
            continue
        except OSError:
            skipped["unreadable"] += 1
            continue

        lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        language = EXTENSION_LANGUAGES.get(path.suffix.lower(), "Other")

        total_lines += lines
        total_bytes += size
        lang_files[language] += 1
        lang_lines[language] += lines

        if language == "Python":
            symbols = _extract_python_symbols(text)
        else:
            symbols = _extract_regex_symbols(language, text)

        file_insights.append(
            FileInsight(
                path=rel_str,
                language=language,
                lines=lines,
                bytes_size=size,
                symbols=symbols,
            )
        )

        # Test files can also leak real secrets. Fixtures must use simulated values.
        for idx, raw_line in enumerate(text.splitlines(), start=1):
            for kind, pat in SECRET_PATTERNS:
                if pat.search(raw_line):
                    secrets.append(SecretFinding(kind=kind, file=rel_str, line=idx))

    languages: Dict[str, Dict[str, int]] = {}
    for lang, loc in lang_lines.most_common():
        languages[lang] = {"files": lang_files[lang], "lines": loc}

    largest = sorted(file_insights, key=lambda f: f.lines, reverse=True)[:10]

    # Compute transparent 0-100 engineering health score
    score = 20  # baseline for having inspectable source code
    if has_readme:
        score += 20
    if has_license:
        score += 15
    if has_tests:
        score += 20
    if has_ci:
        score += 15
    if not secrets:
        score += 10
    else:
        score = max(0, score - 25)

    return RepoReport(
        root_name=root.name,
        root_path=str(root),
        total_files=len(file_insights),
        total_lines=total_lines,
        total_bytes=total_bytes,
        languages=languages,
        top_dirs=dict(top_dirs.most_common(12)),
        manifests=manifests[:20],
        has_readme=has_readme,
        has_license=has_license,
        has_tests=has_tests,
        has_ci=has_ci,
        health_score=score,
        largest_files=largest,
        files=file_insights,
        secrets=secrets,
        skipped=dict(sorted(skipped.items())),
    )
