# Sloperator

A tree-walking [SlopLang](docs/spec.md) interpreter written in Python. See the [language specification](docs/spec.md) for syntax, semantics, and examples.

## Quick Start

Files use the `.slop` extension and run with:

```bash
uv run sloperator.py path/to/program.slop
```

Check syntax without executing:

```bash
uv run sloperator.py --check path/to/program.slop
```

## Validation

```bash
uv run pytest              # tests
uv run ruff format --check # formatting
uv run ruff check          # linting
uv run ty check            # type checking
```

## Playground

```bash
uv run playground/server.py
```

Then open <http://localhost:8080>.

## Layout

| Path | What it is |
| --- | --- |
| `sloperator.py` | Command-line entrypoint |
| `sloperator/lexer/` | Source text to tokens |
| `sloperator/parser/` | Tokens to AST (`ast.py` holds node definitions) |
| `sloperator/evaluator/` | Walks the AST: values, environments, interpreter |
| `sloperator/runner.py` | Runs source through all three stages |
| `docs/spec.md` | The language specification |
| `examples/` | Example programs |
| `tests/` | Pytest suite |
| `playground/` | Web server and editor page for running programs |
