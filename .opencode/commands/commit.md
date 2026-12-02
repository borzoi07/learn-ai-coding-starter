---
description: Review pending changes, commit them with the given message, then rebase onto origin/main
---

Review the pending changes, commit them, and rebase onto `main`.

Repository status:

!`git status --short`

Diff of tracked changes:

!`git diff HEAD`

Use this as the commit message, verbatim and without rewriting it:

$ARGUMENTS

Steps:

1. Review the status and diff above. If anything looks wrong or out of scope, stop and report it instead of committing.
2. If no commit message was provided above, stop and ask for one.
3. Stage all project changes with `git add -A`.
4. Commit with the provided message exactly as given, using a regular `git commit -m` (quote the message safely).
5. Run `git pull --rebase origin main`.
6. Report the new commit and whether the rebase succeeded.
