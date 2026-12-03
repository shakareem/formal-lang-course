"""Generate the ANTLR parser for the task 11 query language."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    sys.path.insert(0, str(ROOT))
    generation = importlib.import_module("project.graph_query_language.generation")
    return generation.main()


if __name__ == "__main__":
    sys.exit(main())
