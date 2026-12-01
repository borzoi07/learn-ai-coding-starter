---
name: create-and-validate
description: Create a runnable SlopLang example with an exact-output test for a feature in docs/spec.md, then run the full validation suite.
---

# Create and validate

Chain two existing skills. Do not restate their instructions here.

## Workflow

1. Load the `create-test-program` skill and follow it to add the example in
   `examples/` and its exact-output test in `tests/test_example_outputs.py`.
   The user may name the feature or point to a section of `docs/spec.md`; if it is
   ambiguous, ask before writing anything.

2. Load the `validate` skill and run every check it lists, in that order.

## Done when

- Both referenced skills' own "Done when" criteria are met.
- The full validation suite passes.
- No interpreter, spec, or unrelated example files were changed.
