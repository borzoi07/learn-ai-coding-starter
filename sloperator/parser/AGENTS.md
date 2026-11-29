# Parser conventions

`parser.py` is a hand-written recursive-descent parser. `docs/spec.md` defines the grammar.

## One method per grammar rule

Give each rule in the spec its own `Parser` method, named after the rule (`declaration`, `if_stmt`, `expression`, `logic_or`, `primary`, ...). A rule's method should only handle that rule, delegating to the methods for the rules it references.

- Do not fold two rules into one method or split one rule across several unless the spec does too.
- Helpers that are not grammar rules are fine, but name them so they don't read as rules (for example `expect`, `match`, `terminator`, `error`). When a rule needs a helper for readability, keep the rule method as the entry point.
- Adding a language feature means adding the matching method (and AST node), not growing an existing rule's method with unrelated alternatives.

## Syntax errors describe the token that was found

Every syntax error must tell the user what was actually there, not just what was expected.

- Raise through `self.error(token, message)`, which appends `, found '<lexeme>'` or `, but reached end of file` for `EOF`.
- Write the message as the expectation only; do not repeat the found token yourself. For example:
  - `self.expect(TokenType.RIGHT_PAREN, "expected ')' after arguments")`
  - `raise self.error(token, "expected an expression")`
- Point at the offending token (`self.peek()` / the token passed to `error`), so the line number matches the token being reported.
- The only exceptions are errors about context rather than a token mismatch, such as duplicate parameters or `ship` outside a `clanker`; those may construct `SlopSyntaxError` directly.
- Error messages are part of the public diagnostics. Tests assert exact strings, so update them when wording changes.
