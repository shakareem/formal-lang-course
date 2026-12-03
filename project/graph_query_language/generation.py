"""Generate the Python ANTLR parser for the query language grammar."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ANTLR_VERSION = "4.13.1"
ANTLR_JAR_NAME = f"antlr-{ANTLR_VERSION}-complete.jar"
ANTLR_URL = f"https://www.antlr.org/download/{ANTLR_JAR_NAME}"

ROOT = Path(__file__).resolve().parents[2]
GRAMMAR = ROOT / "project" / "graph_query_language" / "grammar" / "QueryLanguage.g4"
OUTPUT_DIR = ROOT / "project" / "graph_query_language" / "generated"

GENERATED_FILES = (
    OUTPUT_DIR / "__init__.py",
    OUTPUT_DIR / "QueryLanguageLexer.py",
    OUTPUT_DIR / "QueryLanguageParser.py",
)


def _cache_dir() -> Path:
    cache = os.environ.get("ANTLR_CACHE")
    return Path(cache) if cache else Path.home() / ".cache" / "antlr"


def find_antlr_jar() -> Path:
    candidates = []
    if jar := os.environ.get("ANTLR_JAR"):
        candidates.append(Path(jar))
    candidates.append(_cache_dir() / ANTLR_JAR_NAME)
    candidates.append(Path.home() / ".antlerinator" / ANTLR_JAR_NAME)

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    jar_path = _cache_dir() / ANTLR_JAR_NAME
    jar_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        urllib.request.urlretrieve(ANTLR_URL, jar_path)
    except OSError as error:
        raise RuntimeError(
            f"Could not download ANTLR from {ANTLR_URL}. "
            "Set ANTLR_JAR to an existing antlr-4.13.1-complete.jar."
        ) from error
    return jar_path


def _generated_parser_is_up_to_date() -> bool:
    if not all(path.is_file() for path in GENERATED_FILES):
        return False
    grammar_mtime = GRAMMAR.stat().st_mtime
    return all(path.stat().st_mtime >= grammar_mtime for path in GENERATED_FILES)


def _rewrite_imports() -> None:
    replacements = {
        "from QueryLanguageLexer import QueryLanguageLexer": (
            "from .QueryLanguageLexer import QueryLanguageLexer"
        ),
        "from QueryLanguageParser import QueryLanguageParser": (
            "from .QueryLanguageParser import QueryLanguageParser"
        ),
    }
    for path in OUTPUT_DIR.glob("*.py"):
        source = path.read_text(encoding="utf-8")
        for old, new in replacements.items():
            source = source.replace(old, new)
        path.write_text(source, encoding="utf-8")


def generate_parser(force: bool = False) -> Path:
    """Generate the lexer and parser modules and return the output directory."""
    if not force and _generated_parser_is_up_to_date():
        return OUTPUT_DIR

    java = shutil.which("java")
    if java is None:
        raise RuntimeError(
            "Java is required to generate the ANTLR parser. Install a JRE or "
            "set ANTLR_JAR to a pre-downloaded ANTLR jar."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    jar = find_antlr_jar()
    subprocess.run(
        [
            java,
            "-jar",
            str(jar),
            "-Dlanguage=Python3",
            "-o",
            str(OUTPUT_DIR),
            str(GRAMMAR),
        ],
        check=True,
    )

    # ANTLR emits absolute imports; the generated modules live in a package.
    _rewrite_imports()
    (OUTPUT_DIR / "__init__.py").write_text(
        "from .QueryLanguageLexer import QueryLanguageLexer\n"
        "from .QueryLanguageParser import QueryLanguageParser\n",
        encoding="utf-8",
    )
    return OUTPUT_DIR


def ensure_generated() -> Path:
    """Generate the parser only when it is missing or older than the grammar."""
    return generate_parser(force=False)


def main() -> int:
    output = generate_parser(force=True)
    print(f"Generated ANTLR parser in {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
