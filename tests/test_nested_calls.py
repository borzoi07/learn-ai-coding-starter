from sloperator.lexer import tokenize
from sloperator.parser import parse
from sloperator.parser.ast import Call, ExprStmt, Literal, Variable
from sloperator.runner import run_source

SOURCE = """clanker add(left, right) {
    ship left + right✨
}
hallucinate(add(1, 2))✨"""


def test_call_used_directly_as_an_argument_is_evaluated():
    result = run_source(SOURCE)
    assert result.stdout == "3\n"
    assert result.stderr == ""
    assert result.exit_code == 0


def test_parser_recognizes_nested_call_as_an_argument():
    (statement,) = parse(tokenize("hallucinate(add(1, 2))✨"))
    assert isinstance(statement, ExprStmt)

    outer = statement.expression
    assert isinstance(outer, Call)
    assert isinstance(outer.callee, Variable) and outer.callee.name.lexeme == "hallucinate"

    (argument,) = outer.arguments
    assert isinstance(argument, Call)
    assert isinstance(argument.callee, Variable) and argument.callee.name.lexeme == "add"
    assert len(argument.arguments) == 2
    assert all(isinstance(value, Literal) for value in argument.arguments)
    assert [value.value for value in argument.arguments] == [1, 2]
