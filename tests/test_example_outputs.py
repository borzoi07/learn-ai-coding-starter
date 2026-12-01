"""Exact expected stdout for example programs."""

from pathlib import Path

from sloperator.runner import RunResult, run_source

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def run_example(name: str) -> RunResult:
    return run_source((EXAMPLES / name).read_text(encoding="utf-8"))


def assert_example_output(name: str, expected: str) -> None:
    result = run_example(name)
    assert result.exit_code == 0
    assert result.stderr == ""
    assert result.stdout == expected


def test_equality_output():
    assert_example_output(
        "equality.slop",
        "✅\n❌\n❌\n",
    )


def test_short_circuit_output():
    assert_example_output(
        "short-circuit.slop",
        "❌\n✅\n",
    )
