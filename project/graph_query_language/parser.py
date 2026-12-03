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


_END_OF_FILE_MARKER = "<EOF>"


def _strip_grammarinator_eof_marker(program: str) -> str:
    """Remove the literal EOF marker written by Grammarinator's serializer."""
    stripped = program.rstrip()
    if stripped.endswith(_END_OF_FILE_MARKER):
        return stripped[: -len(_END_OF_FILE_MARKER)].rstrip()
    return program


def program_to_tree(program: str) -> tuple[ParserRuleContext, bool]:
    """Parse a program and report whether it is syntactically valid."""
    errors = _SyntaxErrorListener()
    program = _strip_grammarinator_eof_marker(program)

    lexer = QueryLanguageLexer(InputStream(program))
    lexer.removeErrorListeners()
    lexer.addErrorListener(errors)

    parser = QueryLanguageParser(CommonTokenStream(lexer))
    parser.removeErrorListeners()
    parser.addErrorListener(errors)

    tree = parser.prog()
    return tree, not errors.errors
