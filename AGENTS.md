# SlopLang

A tree-walking interpreter for a deliberately silly language, written in Python 3.13 and managed with `uv`. `docs/spec.md` is the language source of truth; `README.md` is the short version.

## Commands

Run from the repository root and use `uv run` (not bare `python`/`pytest`).

```bash
uv run sloperator.py path/to/program.slop          # execute
uv run sloperator.py --check path/to/program.slop  # parse only
uv run pytest                                      # all tests
uv run pytest tests/test_parser.py::test_name      # one test
uv run pytest tests/test_parser.py                 # one file
uv run ruff format --check                         # formatting check
uv run ruff format                                 # apply formatting
uv run ruff check                                  # lint
uv run ty check                                    # typecheck (see below)
uv run playground/server.py [port]                 # playground, default 8080
```

Standard validation order: `pytest` -> `ruff format --check` -> `ruff check`. The `validate` skill (`.agents/skills/validate/SKILL.md`) runs exactly those three. The README also lists `ty check`, but it currently fails on a test-only type error at `tests/test_nested_calls.py:32`; treat that as pre-existing, not a regression.

CLI exit codes are `0` success, `1` SlopLang error, `2` usage or unreadable file.

In OpenCode, prefer the `run_slop` tool for `.slop` files. It is provided by `.opencode/plugins/run-slop.ts`, resolves relative paths from the project root, and runs `uv run --no-active sloperator.py`. Shell commands are ask-gated by `opencode.jsonc`, and reading `*.env` is denied. No environment variables are needed. The `review` primary agent (`.opencode/agents/review.md`) is read-only.

## SlopLang gotchas

- `.slop` syntax is Unicode: strings use `“ ”`, statements end with `✨`, comments start with `—`, booleans are `✅`/`❌`. Straight quotes, `;`, and `//` are lexical errors. Newlines do not terminate statements.
- Conditions require real booleans; there is no truthiness or implicit conversion (`✅ != 1`, `“1” != 1`).
- Numbers are arbitrary-precision ints; division truncates toward zero (`-7 / 2 == -3`), not Python floor division. There are no floats.
- The language is intentionally minimal: no arrays, maps, `for`, `break`, modules, imports, or file/user I/O. `hallucinate` is the only builtin.
- `clanker` declares functions; `ship` returns and is legal only inside one. A function must be declared before its first call (mutual recursion works if both declarations precede the call). Call depth is capped at 500; exceeding it is a `stack overflow` runtime error.

## Architecture

Pipeline: `sloperator/lexer` -> `sloperator/parser` (recursive descent; AST dataclasses in `parser/ast.py`) -> `sloperator/evaluator` (match-based tree walker, environment chain, values). `sloperator/runner.py` wires all three and is what both the CLI and tests call. There is no installed CLI or `__main__.py`; the root `sloperator.py` is the entrypoint.

- Expected failures are `SlopError` subclasses (`LexicalError`, `SlopSyntaxError`, `SlopRuntimeError`) with a line and message. `runner.py` catches them and the CLI maps them to exit code 1; never let a Python traceback escape.
- `ship` is implemented with the `ShipSignal` exception. Adding a language feature usually means: AST node in `parser/ast.py`, parser rule, interpreter `execute`/`evaluate` case, tests, and `docs/spec.md`.
- Scoping: each block gets a fresh `Environment`; assignment walks outward to the nearest binding; `loadbearing` and `clanker` bindings are immutable.
- `runner.py` raises Python's recursion limit to 20,000, but user call depth is separately capped at 500.

## Tests

- `tests/test_examples.py` runs every `examples/*.slop` and requires a clean exit, empty stderr, and non-empty stdout. Any new example must print something.
- Error tests assert exact `SlopLang <kind> error at line N: ...` strings, including line numbers. Update them when changing diagnostics or line accounting.
- `pytest` sets `pythonpath = ["."]`; imports are `sloperator.*`. Run from the repo root.
- Test actual implementation, do not duplicate logic into tests

## Known spec/code deviations

`docs/spec.md` is authoritative, but these current gaps are not covered by tests:

- `ralph` executes its body once before the first condition check (`sloperator/evaluator/interpreter.py:76`), despite the spec saying the condition is checked before each iteration.
- Parser precedence puts `==`/`!=` above comparisons (`sloperator/parser/parser.py:150-168`), opposite the spec's precedence table.
- A bare `{ ... }` block is parented to `globals` (`sloperator/evaluator/interpreter.py:82`), so it cannot see enclosing locals.

`REVIEW_RESULTS.md` is a historical review artifact, not a current task list.
