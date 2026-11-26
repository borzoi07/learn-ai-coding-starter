"""Regression tests for the residual ``LexicalError`` coverage gaps.

``tests/test_lexer.py`` already exercises every ``raise LexicalError(...)``
site in ``sloperator/lexer/scanner.py``. The cases here cover what that suite
leaves untested:

* line-number tracking across newlines for every throw site;
* runner and ``--check`` parity for lexical errors that were only unit-tested;
* the ``LexicalError`` class contract;
* a bare variation selector (the generic unexpected-character branch).
"""

import subprocess
import sys
from pathlib import Path

import pytest

from sloperator.errors import LexicalError, SlopError
from sloperator.lexer import tokenize
from sloperator.runner import check_source, run_source

ROOT = Path(__file__).resolve().parent.parent
INTERPRETER = ROOT / "sloperator.py"

PREFIX = "slop x = 1✨\n"

# Every LexicalError throw site, triggered after a newline so the reported
# line must have advanced from 1 to 2.
LINE_2_ERRORS = [
    (PREFIX + "// nope", 2, "comments start with an em dash (—), not //"),
    (PREFIX + '"hi"', 2, "straight quotes are not supported, use “ and ” for strings"),
    (PREFIX + "x;", 2, "semicolons are not supported, end statements with ✨"),
    (PREFIX + "– nope", 2, "'–' is an en dash, comments start with an em dash (—)"),
    (PREFIX + "x”", 2, "unexpected closing quote ” without an opening “"),
    (PREFIX + "a & b", 2, "unexpected character '&', did you mean '&&'?"),
    (PREFIX + "a | b", 2, "unexpected character '|', did you mean '||'?"),
    (PREFIX + "@", 2, "unexpected character '@'"),
    (PREFIX + "“abc", 2, "unterminated string"),
    (PREFIX + "“abc\n”", 2, "unterminated string"),
    (PREFIX + "“a\\", 2, "unterminated string"),
    (PREFIX + "“a\\q”", 2, "unknown escape sequence '\\q'"),
]


@pytest.mark.parametrize(("source", "line", "message"), LINE_2_ERRORS)
def test_lexical_error_reports_line_after_newlines(source: str, line: int, message: str):
    with pytest.raises(LexicalError) as info:
        tokenize(source)
    assert info.value.line == line
    assert info.value.message == message
    assert str(info.value) == f"SlopLang lexical error at line {line}: {message}"


# Lexical errors that ``tests/test_errors.py`` did not cover through the runner.
RUNNER_CASES = [
    ("// nope", 1, "comments start with an em dash (—), not //"),
    ("a & b✨", 1, "unexpected character '&', did you mean '&&'?"),
    ("a | b✨", 1, "unexpected character '|', did you mean '||'?"),
    ("@✨", 1, "unexpected character '@'"),
    ("x”", 1, "unexpected closing quote ” without an opening “"),
    (PREFIX + "@", 2, "unexpected character '@'"),
]


@pytest.mark.parametrize(("source", "line", "message"), RUNNER_CASES)
def test_run_source_reports_lexical_errors(source: str, line: int, message: str):
    result = run_source(source)
    assert result.stdout == ""
    assert result.stderr == f"SlopLang lexical error at line {line}: {message}\n"
    assert result.exit_code == 1


@pytest.mark.parametrize(("source", "line", "message"), RUNNER_CASES)
def test_check_source_reports_lexical_errors(source: str, line: int, message: str):
    error = check_source(source)
    assert isinstance(error, LexicalError)
    assert error.line == line
    assert error.message == message
    assert str(error) == f"SlopLang lexical error at line {line}: {message}"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(INTERPRETER), *args], capture_output=True, encoding="utf-8"
    )


@pytest.mark.parametrize(("source", "line", "message"), RUNNER_CASES)
def test_check_cli_reports_lexical_errors(tmp_path: Path, source: str, line: int, message: str):
    program = tmp_path / "broken.slop"
    program.write_text(source, encoding="utf-8")
    completed = run_cli("--check", str(program))
    assert completed.returncode == 1
    assert completed.stdout == ""
    assert completed.stderr == f"SlopLang lexical error at line {line}: {message}\n"


def test_lexical_error_class_contract():
    error = LexicalError(3, "boom")
    assert isinstance(error, SlopError)
    assert error.kind == "lexical"
    assert error.line == 3
    assert error.message == "boom"
    assert str(error) == "SlopLang lexical error at line 3: boom"


def test_bare_variation_selector_is_an_unexpected_character():
    with pytest.raises(LexicalError) as info:
        tokenize("\ufe0f")
    assert info.value.line == 1
    assert info.value.message == "unexpected character '\ufe0f'"
