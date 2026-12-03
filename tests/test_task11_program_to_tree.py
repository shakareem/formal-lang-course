import pytest
from antlr4 import ParserRuleContext

from project.graph_query_language import program_to_tree, tree_to_program

VALID_PROGRAMS = [
    "",
    "let g is graph",
    'let g is graph\n\tadd vertex 1 to g\nadd edge (1, "a", 2) to g',
    "add vertex 1 to g",
    'add edge (1, "a", 2) to g',
    "remove vertex 1 from g",
    'remove edge (1, "a", 2) from g',
    "remove vertices [1, 2] from g",
    "let x = 0",
    "let x = 42",
    'let x = "a"',
    "let x = y",
    'let x = [1, "a", z]',
    'let x = (1, "a", 2)',
    'let x = "a" | "b"',
    'let x = "a" . "b"',
    'let x = "a" & "b"',
    'let x = "a" ^ [1..]',
    'let x = "a" ^ [1..3]',
    'let x = ("a" . "b") | "c"',
    "let x = return u where u reachable from v in g by q",
    "let x = for v in [1] return u where u reachable from v in g by q",
    "let x = for v in [1] for u in [2] return u, v where u reachable from v in g by q",
    """
    let g is graph
    add edge (1, "a", 2) to g
    add edge (2, "a", 3) to g
    add edge (3, "a", 1) to g
    add edge (1, "c", 5) to g
    add edge (5, "b", 4) to g
    add edge (4, "b", 5) to g
    let q = "a"^[1..3] . q . "b"^[2..3] | "c"
    let r1 = for v in [2] return u where u reachable from v in g by q
    add edge (5, "d", 6) to g
    let r2 = for v in [2,3] return u,v
        where u reachable from v in g by (q . "d")
    """,
]

INVALID_PROGRAMS = [
    "let",
    "let x",
    "let x =",
    "let x = [1, 2",
    'let x = "ab"',
    'let x = "a" ^ [1]',
    'let x = "a" ^ [01]',
    "let x = 01",
    'let x = "a" . ',
    "let x = q ^ [1..3",
    "add edge (1, 2) to g",
    'add edge (1, "a", 2) g',
    "remove vertex from g",
    "for v in [1] return u where u reachable from v in g by q",
    "unknown keyword",
]


@pytest.mark.parametrize("program", VALID_PROGRAMS)
def test_valid_program_returns_parse_tree(program: str) -> None:
    tree, is_valid = program_to_tree(program)

    assert is_valid
    assert isinstance(tree, ParserRuleContext)
    assert tree.getRuleIndex() == 0


@pytest.mark.parametrize("program", INVALID_PROGRAMS)
def test_invalid_program_is_reported(program: str) -> None:
    tree, is_valid = program_to_tree(program)

    assert not is_valid
    assert isinstance(tree, ParserRuleContext)


def test_missing_equals_sign_is_invalid() -> None:
    program = 'let g is graph\nlet q = "a" . q | "b"'
    _, is_valid = program_to_tree(program.replace("=", ""))

    assert not is_valid


def test_missing_comma_is_invalid() -> None:
    program = 'add edge (1, "a", 2) to g'
    _, is_valid = program_to_tree(program.replace(",", ""))

    assert not is_valid


def test_grammarinator_end_of_file_marker_is_ignored() -> None:
    tree, is_valid = program_to_tree("let g is graph <EOF>\n")

    assert is_valid
    assert tree_to_program(tree) == "let g is graph"


def test_end_of_file_marker_may_be_the_whole_program() -> None:
    tree, is_valid = program_to_tree("<EOF>")

    assert is_valid
    assert tree_to_program(tree) == ""


@pytest.mark.parametrize(
    "program",
    [
        "<EOF> let g is graph",
        "let <EOF> g is graph",
        "let g is graph <EOF> <EOF>",
        "let x = <EOF>",
    ],
)
def test_end_of_file_marker_is_only_allowed_at_the_end(program: str) -> None:
    _, is_valid = program_to_tree(program)

    assert not is_valid
