---
name: create-test-program
description: Create a runnable SlopLang example and an exact-output test for a language feature described in docs/spec.md.
---

Create two artifacts for one language feature: a focused program in `examples/`
and an exact-output test in `tests/test_example_outputs.py`.

## Inputs

The user may name a feature (for example, "operator precedence",
"short-circuiting", or "immutable variables") or point to a section of the spec.
If the feature is ambiguous, ask before writing anything.

If the feature is specified but not implemented, report the gap. Do not change
the interpreter or the spec as part of this task.

## Workflow

1. Read `docs/spec.md` and find every section that covers the feature. Note the
   exact syntax, semantics, output formatting, and edge cases. The spec is the
   source of truth; do not infer SlopLang behavior from other languages.

2. Inspect `examples/` and `tests/test_examples.py`. Match the existing style and
   make sure the new program does not duplicate an existing example.

3. Choose a short lowercase filename such as `examples/short_circuit.slop` and
   write a small, focused program that demonstrates the feature without
   unrelated concepts. Add a comment only when it explains the feature.

   - Use the real tokens: smart quotes `“ ”`, em dash comments `—`, statement
     sparkles `✨`, and booleans `✅`/`❌`.
   - Never use straight quotes, `;`, or `//`.
   - Keep the output deterministic, small, and easy to state exactly.

4. Run the example and capture its exact stdout:

   ```bash
   uv run sloperator.py examples/<name>.slop
   ```

   Confirm the exit code is `0`, stderr is empty, and stdout matches what the
   spec says it should. If the implementation disagrees with the spec, stop and
   report the mismatch instead of encoding the bug in a test.

5. Add one exact-output test for the new program in
   `tests/test_example_outputs.py`.

   If the file does not exist, create it with this structure:

   ```python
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
   ```

   Then add a test named after the example:

   ```python
   def test_short_circuit_output():
       assert_example_output(
           "short_circuit.slop",
           "left\nskip\n",
       )
   ```

   If the file already exists, follow its current structure rather than
   rewriting it. The `expected` string must be the literal stdout, including the
   final newline. Do not strip it, and do not weaken the assertion to a
   substring or truthiness check.

6. Run the focused tests:

   ```bash
   uv run pytest tests/test_example_outputs.py tests/test_examples.py
   ```

   The new example must also pass the generic checks in `tests/test_examples.py`,
   so do not modify that file.

7. Run the repository validation from `AGENTS.md`:

   ```bash
   uv run pytest
   uv run ruff format --check
   uv run ruff check
   uv run ty check
   ```

   If formatting fails, run `uv run ruff format` once as the final edit, then
   rerun the checks.

## Done when

- `examples/<name>.slop` demonstrates only the requested feature.
- `tests/test_example_outputs.py` contains an exact stdout assertion for it.
- The focused tests and the full validation suite pass.
- No interpreter, spec, or unrelated example files were changed.
