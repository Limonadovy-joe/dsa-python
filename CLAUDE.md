# dsa

Data structures and algorithms implemented from scratch, as an importable Python
library. Python 3.13.7, uv, pytest, ruff, mypy `--strict`. Standard library only
at runtime.

Read these before working in the repo:

- @docs/architecture.md — package layout and the uv commands
- @docs/conventions.md — how a solution and its test must be written
- @docs/gotchas.md — Python and DSA pitfalls, plus repo quirks
- @docs/definition-of-done.md — acceptance criteria rules and the Definition of Done

## Ground rules

- Before a change is done, all four must pass:
  `uv run ruff format . && uv run ruff check . && uv run mypy && uv run pytest`
- Everything is annotated and `mypy --strict` clean. Containers are generic
  (`class DynamicArray[T]:`), never `Any`-typed.
- Every new solution lands with its mirrored test in `tests/`.
- Public API is the topic package: `from dsa.arrays import DynamicArray`.
- Don't reach for `heapq`, `bisect`, or `collections` inside `dsa/` — implementing
  them is the exercise. They're fine in tests as an oracle.
- **No `Co-Authored-By` trailers.** Never add a co-author line (e.g. Claude Code)
  to commit messages.

## Linear

Configuration (workspace, team, project, state IDs, milestone IDs) is in
`.linear/config.md` — **gitignored**, not committed. Agents must read that
file for IDs.

### Label groups

| Group | Children |
|---|---|
| **Type** (single) | Implementation, Experiment, Benchmark, Analysis, Writing, Literature, Bug, Refactor, Tooling, Visualization |
| **Area** (single) | Arrays, Linked Lists, Stacks, Queues, Trees, Graphs, Heaps, Hashing, Sorting/Searching, Dynamic Programming, Greedy, Backtracking |
| **Component** (single) | Core, Tests, Benchmarks, Notebooks, Report, Infra |
| **Agent** (single) | agent-ready, needs-human |
| **Flag** (single) | Blocked, Needs-supervisor, Reproducibility |

### Workflow rules

- Agents **never** set an issue to Done — only the human does.
- **Every ticket has `## Acceptance criteria`**: ticket-specific, testable, one
  test per criterion for code. A ticket is done when all AC are met **and** the
  Definition of Done checklist is ticked. Both: `docs/definition-of-done.md`.
- `agent-ready` means the spec is clear enough for an agent to implement.
- `needs-human` means the issue requires human judgment (proofs, design, writing voice).
- Status flow: Backlog → Todo → In Progress (agent starts work) → In Review
  (agent opened the PR) → Done (human, after merging).
- Saved Linear views and how to use them: `docs/linear-views.md`. They are
  created by `scripts/linear_setup.py`.
- `/linear-work` orchestrates code changes: `dsa-implementer` writes, `dsa-reviewer`
  reviews, messages pass through `.handoff/DSA-<n>/` (gitignored) until
  `VERDICT: approve`. Contract: `docs/agent-handoff.md`.
- Issue templates live in `.linear/templates/` — agents use them when creating issues.

### Project commands

| Task | Command |
|---|---|
| Full gate | `uv run ruff format . && uv run ruff check . && uv run mypy && uv run pytest` |
| Run benchmarks | `uv run pytest benchmarks/` (once harness is set up) |
| Results directory | `results/<structure>/data/` (measurements), `results/<structure>/report/` (text + graphs) |
| Scaffold performance research | `/perf-research <structure>` (agent) or `uv run python scripts/perf_research.py init <structure>` |
| Refresh measured tables from data | `uv run python scripts/perf_research.py tables <structure>` |
| Report directory (cross-structure) | `report/` |
