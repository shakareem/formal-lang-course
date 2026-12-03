"""Parse-tree traversal helpers."""

from __future__ import annotations

from antlr4 import ParserRuleContext, ParseTreeListener, ParseTreeWalker


class _NodeCounter(ParseTreeListener):
    def __init__(self) -> None:
        self.count = 0

    def enterEveryRule(self, ctx: ParserRuleContext) -> None:
        self.count += 1

    def visitTerminal(self, node) -> None:
        self.count += 1

    def visitErrorNode(self, node) -> None:
        self.count += 1


def nodes_count(tree: ParserRuleContext) -> int:
    """Count all parse-tree nodes, including the EOF terminal."""
    counter = _NodeCounter()
    ParseTreeWalker().walk(counter, tree)
    return counter.count
