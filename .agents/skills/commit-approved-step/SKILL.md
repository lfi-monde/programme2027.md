---
name: Commit Approved Step
description: Use when the user approves a step ("approved", "ship it", "ok", "commit"). Stage exactly that step's files and commit with the agreed message. Never push.
---

# Commit Approved Step

The user is the author; you are the typer. Commit only when they approve, and only the approved step's files.

## Trigger

The user says a step is approved ("approved", "ship it", "commit", "ok"). If it is unclear which step was approved, ask before committing. A plan to commit later ("next commit", "so we can commit", "this will be a commit") is not approval.

## Proposing a commit

Whenever you suggest a commit message, put a copy-pasteable verification block next to it, showing the user how to test the step themselves.

The user's shell is fish. Commands must be fish-valid:

- exit status is `$status`, never `$?`
- command substitution is `set name (command)`, never `$(command)`
- no `export`, no bash arrays, no `PIPESTATUS`

Keep it to the commands that prove this step, not the whole project.

Example:

```fish
nix run .#tests
echo "exit=$status"

git show --stat
```

## Procedure

1. **Verify the tree passes.** Run `nix run .#tests` (the pre-commit hook runs the same command). If it fails, stop and tell the user; never commit a broken tree.
2. **Review what will be committed.** `git status --short`. Stage exactly the step's files with explicit paths (`git add <paths>`). Never `git add -A` or `git add .` — the user may have their own staged or unstaged changes that belong to them.
3. **Commit** with the proposed message (or the user's edited version). Subject style: short imperative, matching `git log`. Never use `--no-verify` to skip the hook.
4. **Report** the new hash (`git log --oneline -1`) and the remaining `git status`.
5. If more steps remain in the backlog, propose the next one and wait for approval as usual.

## Never

- Never push.
- Never commit the user's own staged changes without asking.
- Never amend or rebase a commit that was not made in this session.
