# SlopLang

A tree-walking interpreter for SlopLang, written in Python 3.13 and managed with `uv`.

## Layout

| Path | What it is |
| --- | --- |
| `sloperator.py` | Command-line entrypoint (`--check` parses only) |
| `sloperator/lexer/` | Source text to tokens |
| `sloperator/parser/` | Tokens to AST (`ast.py` holds node definitions) |
| `sloperator/evaluator/` | Walks the AST: values, environments, interpreter |
| `sloperator/runner.py` | Runs source through all three stages; what the CLI and tests call |
| `docs/spec.md` | The language specification |
| `examples/` | Example programs, run by the test suite |
| `tests/` | Pytest suite |
| `playground/` | Web server and editor page for running programs |

Pipeline: `lexer` -> `parser` -> `evaluator`, wired together by `runner.py`. There is no installed CLI or `__main__.py`; the root `sloperator.py` is the entrypoint. CLI exit codes are `0` success, `1` SlopLang error, `2` usage or unreadable file.

## Validation

Run from the repository root with `uv run` (not bare `python`/`pytest`), in this order:

```bash
uv run pytest
uv run ruff format --check
uv run ruff check
uv run ty check
```

All four commands should pass.

After any code change, run the formatter (`uv run ruff format`) as the very last step, once all other edits and checks are finished.

To run only the comparison/equality tests:

```bash
uv run pytest tests/test_comparisons.py
```

## When to add regression tests

- **Bug fix:** add a test that fails before the fix and passes after it.
- **Diagnostic or line-accounting change:** update the exact `SlopLang <kind> error at line N: ...` assertions in `tests/test_errors.py`, which match full strings including line numbers.
- **New language feature:** add parser/evaluator tests, and a new `examples/*.slop` if it is user-facing. `tests/test_examples.py` requires every example to exit cleanly, write nothing to stderr, and print something.
- **Lexer or parser edge case:** add a focused test (see `test_lexer_regression.py`, `test_precedence.py`) rather than relying on an example.

Test the actual implementation; don't reimplement logic inside a test. `pytest` sets `pythonpath = ["."]`, so imports are `sloperator.*` and tests must run from the repo root.

## Language behavior

`docs/spec.md` is the source of truth for syntax, semantics, and operator precedence. Consult it before changing language behavior, and update it alongside the code when behavior intentionally changes.
