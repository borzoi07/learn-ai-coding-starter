import pytest

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


def test_not_flips_booleans_and_double_not_flips_back():
    assert run("hallucinate(!✅, !❌, !!✅)✨") == "❌ ✅ ✅\n"


def test_not_binds_tighter_than_equality():
    assert run("hallucinate(!✅ == ❌)✨") == "✅\n"


@pytest.mark.parametrize(
    ("value", "type_name"),
    [("1", "number"), ("“a”", "string"), ("nothing()", "nil")],
)
def test_not_rejects_non_booleans(value: str, type_name: str):
    result = run_source(f"clanker nothing() {{ }}\nhallucinate(!{value})✨")
    assert result.exit_code == 1
    assert result.stderr == (
        f"SlopLang runtime error at line 2: operand of unary '!' must be a boolean, "
        f"got {type_name}\n"
    )
