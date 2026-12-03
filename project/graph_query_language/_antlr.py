"""Load the generated ANTLR parser."""

from __future__ import annotations

from importlib import import_module

from .generation import ensure_generated

ensure_generated()

QueryLanguageLexer = import_module(
    ".generated.QueryLanguageLexer", __package__
).QueryLanguageLexer
QueryLanguageParser = import_module(
    ".generated.QueryLanguageParser", __package__
).QueryLanguageParser

__all__ = ["QueryLanguageLexer", "QueryLanguageParser"]
