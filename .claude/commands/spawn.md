---
description: Run the herdr `spawn` helper (researcher tab, ticket worktree, or chore task)
argument-hint: researcher ["question"] | DSA-<n> [type desc] | [-d desc] "prompt"
allowed-tools: Bash(spawn:*), Bash(dsa-herdr spawn:*)
---

Run this exactly once with the Bash tool and nothing else:

```bash
spawn $ARGUMENTS
```

Then report its output in one or two lines. Do not answer any question in the
arguments yourself: a `researcher` question goes to the new researcher pane,
which answers and saves it to `docs/research/`.

If it fails because herdr is not running or this shell is not inside herdr,
say so and suggest running `! spawn $ARGUMENTS` from a herdr pane.
