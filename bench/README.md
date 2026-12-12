# xQc-Bench Lite

A coding-agent benchmark built around xQc's rageprompts. Each overlord line (megacook, grief, rat, invariant, no-regress, 200 cars, it works) is turned into a kind of real coding task, and every task is scored by running tests. Nothing the agent says about its own patch counts.

**Paper:** [xqc-bench.pdf](xqc-bench.pdf) (9 pages, LaTeX source in [paper/](paper/))

## What's in it

38 real bug fixes from 10 open-source Python tools: add-trailing-comma, autopep8, click, flake8, isort, pycodestyle, pyflakes, pyupgrade, tomli and vulture. Each task is a maintainer commit. The agent gets the repo at the commit before the fix plus a one-line problem statement. The maintainers' hidden tests must go from failing to passing, and no test that already passed may break.

- The maintainers' own fixes pass 38 of 38.
- 24 of the 38 were committed after July 2026.
- Problem statements are the commit subject lines, word for word, so they're terse.

## Reference run

| Agent | Setting | Resolved |
| --- | --- | --- |
| Frontier coding agent (Claude Code harness) | 1 attempt, statement + base commit, no git history | 26 / 38 (68.4%) |
| your agent here | submissions open | |

This is a pilot with n=38, so the 95% interval is wide (52.5% to 80.9%). It's one agent with one attempt, and the same agent helped build the set. Three tasks leaked before they were attempted. Without them it's 25 of 35. Read it as a check that the harness works, not as a ranking. The paper has the full breakdown and every caveat.

## Files

```
xqc-bench.pdf                     the paper
paper/                            LaTeX source and figure
dataset/xqc-bench-lite.jsonl      the 38 instances
dataset/gold_check.json           maintainer fixes scored: 38 / 38
dataset/baseline_predictions.jsonl  reference run patches
dataset/baseline_results.json     reference run, per task
dataset/baseline_summary.json     every number in the paper
harness/mine.py                   mine + test-filter tasks from any pytest repo
harness/evaluate.py               score a predictions file
harness/make_lite_figure.py       redraw the results figure
THIRD_PARTY_LICENSES.md           licenses of the upstream projects
```

## Run it on your agent

1. Clone each upstream repo into `repos/<name>` and make a Python 3.12 venv per repo in `venvs/<name>` with the package installed editable (`pip install -e .`) plus pytest. Or point `XQC_REPOS` and `XQC_VENVS` somewhere else.
2. For each instance, give your agent the repo at `base_commit` and the `problem_statement`. No git history, no hidden tests.
3. Write one line per task to `predictions.jsonl`: `{"instance_id": "...", "model_patch": "<unified diff>"}`
4. Score it, one task at a time:

```bash
python3 harness/evaluate.py dataset/xqc-bench-lite.jsonl predictions.jsonl results.json
```

If you run tasks from the same repo in one session, do them newest first, or later snapshots will show the agent earlier fixes.

## Licenses

The patches and tests in `dataset/` come from the upstream projects and stay under their MIT or BSD-3-Clause licenses, reproduced in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md). Not affiliated with xQc or with any of these projects.
