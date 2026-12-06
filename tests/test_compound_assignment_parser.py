import pytest

from sloperator.errors import SlopSyntaxError
from sloperator.lexer import TokenType, tokenize
from sloperator.parser import parse
from sloperator.parser.ast import Assign, Binary, Literal


def parse_source(source: str):
    return parse(tokenize(source))


def only_statement(source: str):
    (statement,) = parse_source(source)
    return statement


def test_plus_equal_is_a_single_token():
    tokens = tokenize("n += 3")
    assert [token.type for token in tokens] == [
        TokenType.IDENTIFIER,
        TokenType.PLUS_EQUAL,
        TokenType.NUMBER,
        TokenType.EOF,
    ]
    assert tokens[1].lexeme == "+="


def test_plus_without_equal_is_still_plus():
    tokens = tokenize("n + 3")
    assert [token.type for token in tokens] == [
        TokenType.IDENTIFIER,
        TokenType.PLUS,
        TokenType.NUMBER,
        TokenType.EOF,
    ]


def test_compound_assignment_parses_with_plus_equal_operator():
    statement = only_statement("n += 3 * 4✨")
    assert isinstance(statement, Assign)
    assert statement.name.lexeme == "n"
    assert statement.operator.type is TokenType.PLUS_EQUAL

    value = statement.value
    assert isinstance(value, Binary) and value.operator.type is TokenType.STAR
    assert isinstance(value.left, Literal) and value.left.value == 3
    assert isinstance(value.right, Literal) and value.right.value == 4


def test_plain_assignment_still_parses_with_equal_operator():
    statement = only_statement("n = 3✨")
    assert isinstance(statement, Assign)
    assert statement.name.lexeme == "n"
    assert statement.operator.type is TokenType.EQUAL


def test_compound_assignment_operator_line_is_preserved():
    (_, statement) = parse_source("slop n = 1✨\nn += 2✨")
    assert isinstance(statement, Assign)
    assert statement.operator.line == 2


def test_compound_assignment_is_allowed_inside_a_block():
    (block,) = parse_source("{ n += 1✨ }")
    (statement,) = block.statements
    assert isinstance(statement, Assign)
    assert statement.operator.type is TokenType.PLUS_EQUAL


@pytest.mark.parametrize(
    ("source", "line", "message"),
    [
        ("n += ✨", 1, "expected an expression, found '✨'"),
        ("n += 1", 1, "expected ✨ after assignment, but reached end of file"),
        ("n += 1 += 2✨", 1, "expected ✨ after assignment, found '+='"),
        ("hallucinate(n += 1)✨", 1, "expected ')' after arguments, found '+='"),
        ("+= 1✨", 1, "expected an expression, found '+='"),
        (
            "slop n += 1✨",
            1,
            "expected '=' after variable name, an initializer is required, found '+='",
        ),
        ("slop n = 1✨\nn += ✨", 2, "expected an expression, found '✨'"),
    ],
)
def test_compound_assignment_syntax_errors(source: str, line: int, message: str):
    with pytest.raises(SlopSyntaxError) as info:
        parse_source(source)
    assert info.value.line == line
    assert info.value.message == message
