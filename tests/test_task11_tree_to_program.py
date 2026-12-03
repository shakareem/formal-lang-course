import pytest

from project.graph_query_language import nodes_count, program_to_tree, tree_to_program

PROGRAMS = [
    "",
    "let g is graph",
    'add edge (1, "a", 2) to g',
    "add vertex 7 to g",
    'remove edge (1, "a", 2) from g',
    "remove vertex 7 from g",
    "remove vertices [1, 2, 3] from g",
    "let x = 0",
    "let x = 42",
    'let x = "a"',
    "let x = y",
    'let x = [1, "a", z]',
    'let x = (1, "a", 2)',
    'let x = "a" | "b" . "c" & "d"',
    'let x = "a" ^ [1..3]',
    'let x = "a" ^ [1..]',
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


def test_empty_program_is_rebuilt_as_empty_string() -> None:
    tree, is_valid = program_to_tree("")

    assert is_valid
    assert tree_to_program(tree) == ""


@pytest.mark.parametrize("program", PROGRAMS)
def test_rebuilt_program_is_valid_and_keeps_tree_size(program: str) -> None:
    tree_before, is_valid = program_to_tree(program)
    rebuilt = tree_to_program(tree_before)
    tree_after, rebuilt_is_valid = program_to_tree(rebuilt)

    assert is_valid
    assert rebuilt_is_valid
    assert nodes_count(tree_before) == nodes_count(tree_after)


@pytest.mark.parametrize("program", PROGRAMS)
def test_rebuilt_program_is_stable(program: str) -> None:
    tree, is_valid = program_to_tree(program)
    rebuilt_once = tree_to_program(tree)
    rebuilt_twice = tree_to_program(program_to_tree(rebuilt_once)[0])

    assert is_valid
    assert rebuilt_once == rebuilt_twice


def test_simple_program_keeps_its_text() -> None:
    tree, is_valid = program_to_tree("let g is graph")

    assert is_valid
    assert tree_to_program(tree) == "let g is graph"


def test_rebuilt_program_does_not_contain_service_tokens() -> None:
    tree, is_valid = program_to_tree('let x = "a" . "b"')

    assert is_valid
    rebuilt = tree_to_program(tree)
    assert "<EOF>" not in rebuilt
    assert '"a"' in rebuilt
    assert '"b"' in rebuilt


def test_rebuilt_program_preserves_the_original_layout() -> None:
    program = '  let g is graph\n\tadd edge (1,"a",2) to g  '
    tree, is_valid = program_to_tree(program)

    assert is_valid
    assert tree_to_program(tree) == program


def test_rebuilt_statement_subtree_preserves_its_text() -> None:
    tree, is_valid = program_to_tree("let g is graph\nlet x = 0")

    assert is_valid
    assert tree_to_program(tree.stmt(0)) == "let g is graph"
