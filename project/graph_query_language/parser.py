"""Parsing for the task 11 query language."""

from __future__ import annotations

from antlr4 import CommonTokenStream, InputStream, ParserRuleContext
from antlr4.error.ErrorListener import ErrorListener

from ._antlr import QueryLanguageLexer, QueryLanguageParser


class _SyntaxErrorListener(ErrorListener):
    def __init__(self) -> None:
        self.errors: list[tuple[int, int, str]] = []

    def syntaxError(
        self,
        recognizer,
        offending_symbol,
        line: int,
        column: int,
        msg: str,
        error,
    ) -> None:
        self.errors.append((line, column, msg))


def program_to_tree(program: str) -> tuple[ParserRuleContext, bool]:
    """Parse a program and report whether it is syntactically valid."""
    errors = _SyntaxErrorListener()

    lexer = QueryLanguageLexer(InputStream(program))
    lexer.removeErrorListeners()
    lexer.addErrorListener(errors)

    parser = QueryLanguageParser(CommonTokenStream(lexer))
    parser.removeErrorListeners()
    parser.addErrorListener(errors)

    tree = parser.prog()
    return tree, not errors.errors
