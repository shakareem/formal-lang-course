"""Parse-tree traversal helpers."""

from __future__ import annotations

from antlr4 import ParserRuleContext, ParseTreeListener, ParseTreeWalker, Token


class _NodeCounter(ParseTreeListener):
    def __init__(self) -> None:
        self.count = 0

    def enterEveryRule(self, ctx: ParserRuleContext) -> None:
        self.count += 1

    def visitTerminal(self, node) -> None:
        self.count += 1

    def visitErrorNode(self, node) -> None:
        self.count += 1


class _ProgramCollector(ParseTreeListener):
    def __init__(self, start: int | None) -> None:
        self._position = start
        self._has_source = start is not None
        self._source_parts: list[str] = []
        self._tokens: list[str] = []

    def visitTerminal(self, node) -> None:
        token = node.symbol
        if token.type != Token.EOF:
            self._tokens.append(node.getText())

        source = token.getInputStream()
        if not self._has_source or source is None:
            self._has_source = False
            return

        if token.type == Token.EOF:
            self._source_parts.append(source.getText(self._position, source.size - 1))
            self._position = source.size
        else:
            self._source_parts.append(source.getText(self._position, token.stop))
            self._position = token.stop + 1

    def visitErrorNode(self, node) -> None:
        self.visitTerminal(node)

    def get_text(self) -> str:
        if self._has_source:
            return "".join(self._source_parts)
        return " ".join(self._tokens)


def nodes_count(tree: ParserRuleContext) -> int:
    """Count all parse-tree nodes, including the EOF terminal."""
    counter = _NodeCounter()
    ParseTreeWalker().walk(counter, tree)
    return counter.count


def tree_to_program(tree: ParserRuleContext) -> str:
    """Rebuild the source text, preserving whitespace when the tree keeps it."""
    start = (
        0
        if tree.parentCtx is None
        else (tree.start.start if tree.start is not None else None)
    )
    collector = _ProgramCollector(start)
    ParseTreeWalker().walk(collector, tree)
    return collector.get_text()
