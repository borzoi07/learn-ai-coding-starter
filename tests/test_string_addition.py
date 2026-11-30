import pytest

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    return result.stdout


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("“” + “slop”", "slop"),
        ("“slop” + “”", "slop"),
        ("“” + “”", ""),
        ("“café” + “✨”", "café✨"),
    ],
)
def test_string_addition(expression: str, expected: str):
    assert run(f"hallucinate({expression})✨") == f"{expected}\n"


def test_adding_empty_string_leaves_original_unchanged():
    assert (
        run("hallucinate(“” + “slop”)✨\nhallucinate(“slop” + “”)✨\nhallucinate(“café” + “✨”)✨")
        == "slop\nslop\ncafé✨\n"
    )
