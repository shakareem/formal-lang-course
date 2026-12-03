import pytest

from project.graph_query_language import nodes_count, program_to_tree


def test_empty_program_contains_only_root_and_eof() -> None:
    tree, is_valid = program_to_tree("")

    assert is_valid
    assert nodes_count(tree) == 2


def test_nodes_count_includes_rule_and_terminal_nodes() -> None:
    tree, is_valid = program_to_tree('add edge (1, "a", 2) to g')

    assert is_valid
    assert nodes_count(tree) == 20


def test_nodes_count_of_declaration() -> None:
    tree, is_valid = program_to_tree("let g is graph")

    assert is_valid
    assert nodes_count(tree) == 8


@pytest.mark.parametrize(
    "program",
    [
        'let x = "a" . "b" | "c"',
        "let r = for v in [1] return u where u reachable from v in g by q",
        'add edge (1, "a", 2) to g',
        "remove vertices [1, 2] from g",
    ],
)
def test_whitespace_does_not_create_tree_nodes(program: str) -> None:
    compact_tree, is_valid = program_to_tree(program)
    spaced_tree, spaced_is_valid = program_to_tree(
        program.replace(" ", "\n\t").replace(",", " , ")
    )

    assert is_valid
    assert spaced_is_valid
    assert nodes_count(compact_tree) == nodes_count(spaced_tree)


def test_program_with_two_statements_has_more_nodes() -> None:
    one_statement, is_valid = program_to_tree("let g is graph")
    two_statements, two_are_valid = program_to_tree("let g is graph\nadd vertex 1 to g")

    assert is_valid
    assert two_are_valid
    assert nodes_count(two_statements) > nodes_count(one_statement)


def test_nodes_are_counted_even_for_recovered_tree() -> None:
    tree, is_valid = program_to_tree('add edge (1 "a" 2) to g')

    assert not is_valid
    assert nodes_count(tree) > 0
