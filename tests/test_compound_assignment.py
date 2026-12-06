import pytest

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def test_compound_assignment_adds_the_right_hand_expression():
    source = """slop n = 2✨
n += 3 * 4✨
hallucinate(n)✨"""
    assert run(source) == "14\n"


def test_right_hand_side_is_evaluated_before_the_current_value_is_read():
    source = """slop n = 2✨
clanker bump() {
    n = 10✨
    ship 1✨
}
n += bump()✨
hallucinate(n)✨"""
    assert run(source) == "11\n"


def test_right_hand_side_runs_before_a_missing_target_is_reported():
    result = run_source("missing += hallucinate(“rhs”)✨")
    assert result.stdout == "rhs\n"
    assert result.stderr == "SlopLang runtime error at line 1: undefined variable 'missing'\n"


def test_compound_assignment_joins_strings():
    source = """slop greeting = “hello”✨
greeting += “ ”✨
greeting += “slop”✨
hallucinate(greeting)✨"""
    assert run(source) == "hello slop\n"


def test_compound_assignment_updates_the_nearest_variable():
    source = """slop score = 1✨
{
    slop score = 2✨
    {
        score += 3✨
    }
    hallucinate(score)✨
}
hallucinate(score)✨"""
    assert run(source) == "5\n1\n"


def test_compound_assignment_updates_function_parameters():
    source = """clanker add_ten(n) {
    n += 10✨
    ship n✨
}
hallucinate(add_ten(5))✨"""
    assert run(source) == "15\n"


def test_compound_assignment_updates_a_global_from_a_function():
    source = """slop total = 0✨
clanker add(n) {
    total += n✨
}
add(5)✨
add(7)✨
hallucinate(total)✨"""
    assert run(source) == "12\n"


@pytest.mark.parametrize(
    ("source", "stderr"),
    [
        (
            "missing += 1✨",
            "SlopLang runtime error at line 1: undefined variable 'missing'\n",
        ),
        (
            "loadbearing LIMIT = 100✨\nLIMIT += 1✨",
            "SlopLang runtime error at line 2: cannot assign to loadbearing 'LIMIT'\n",
        ),
        (
            "slop n = 1✨\nn += “x”✨",
            "SlopLang runtime error at line 2: operands of '+=' must both be numbers or "
            "both be strings, got number and string\n",
        ),
        (
            "slop s = “x”✨\ns += 1✨",
            "SlopLang runtime error at line 2: operands of '+=' must both be numbers or "
            "both be strings, got string and number\n",
        ),
        (
            "slop flag = ✅✨\nflag += ❌✨",
            "SlopLang runtime error at line 2: operands of '+=' must both be numbers or "
            "both be strings, got boolean and boolean\n",
        ),
    ],
)
def test_compound_assignment_runtime_errors(source: str, stderr: str):
    result = run_source(source)
    assert result.exit_code == 1
    assert result.stderr == stderr
