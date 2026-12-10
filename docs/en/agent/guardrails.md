# Guardrails (Claude Code)

vibeissue gets work **to** your agent through GitHub Issues. Guardrails control **how** the agent does that work: they keep it in scope and stop it from claiming "done" while tests fail.

They are **enforced by Claude Code hooks**, not just written as instructions. When the agent breaks a rule, the action is blocked and the agent is told why.

```
GitHub issue → plan → scoped edits → automatic verification → lesson learned → PR that closes the issue
```

## Install

```bash
pip install -U vibeissue
vibeissue guardrails init            # in your project root
# or, when adopting a new project:
vibeissue-adopt --target ../my-repo --repo myorg/my-app --guardrails
```

Commit the generated files, then open the project in Claude Code and run:

```
/next 42
```

## What gets blocked

| When | Blocked if |
|---|---|
| Any file edit | no `.claude/task/PLAN.md` · empty goal · file not listed in the plan · protected file (hooks, config, `.env`) |
| Any shell command | `push --force`, `reset --hard`, `rm -rf`, `--no-verify`, installing dependencies, writing files through the shell, … |
| Agent says it's done | verification fails · acceptance criteria not checked · files changed outside the plan · diff too large |

After `max_verify_attempts` failed attempts the agent may stop, but it must mark the task as **Blocked** in the plan. It does not loop forever burning tokens.

## Verification is automatic

You don't need to know the test or lint commands. vibeissue detects them from your project files:

| Project | Commands |
|---|---|
| Python | syntax check, `pytest` (if tests exist), `ruff` (if configured) |
| Node / Vite / React | `lint`, `typecheck`, `test`, `build` scripts found in `package.json` |
| Jekyll | `jekyll build` |
| Go / Rust / .NET / PHP | standard build and test commands |

See what was detected:

```bash
vibeissue guardrails detect
```

The agent also sees this list at the start of every session.

To force your own commands, edit `.claude/guardrails.json`:

```json
"verify_commands": ["npm run lint", "npm test -- --run"]
```

## The plan

Every task starts from `.claude/task/PLAN.md`:

```markdown
## Goal
Fix date parsing for ISO strings with timezone.

## Files
- src/dates.py
- tests/test_dates.py

## Acceptance criteria
- [x] Test reproduces the bug (red, then green)
- [x] All verification commands pass
- [x] No file changed outside "Files"
```

Section names are accepted in English or Italian (`Goal`/`Obiettivo`, `Files`/`File`, `Acceptance criteria`/`Criteri di accettazione`). The template language is chosen with `vibeissue guardrails init --lang en|it` (default `en`).

## Lessons

`LESSONS.md` is the project's memory. The agent reads it before each issue and adds one line when it fixes a mistake it could repeat:

```markdown
- [tests] Don't hit the real API in tests -> use the mock in tests/conftest.py (#31)
```

## Configuration

`.claude/guardrails.json` is the only file you should edit.

| Key | Default | Meaning |
|---|---|---|
| `verify_commands` | `"auto"` | `"auto"` or a list of commands |
| `max_changed_lines` | `400` | Max changed lines vs last commit |
| `max_changed_files` | `12` | Max changed files |
| `max_verify_attempts` | `4` | Blocked stops before the agent may give up |
| `protected` | hooks, settings, `.env*`, `.git` | Never editable |
| `always_allowed` | plan, `LESSONS.md` | Always editable |
| `ignore_changes` | build outputs, logs | Not counted in the diff |
| `blocked_bash` | see file | Forbidden substrings in shell commands |

## Other agents

Hooks are a Claude Code feature. With Cursor, Copilot and others you still get the same workflow as **written rules** in `AGENTS.md`, and you can enforce the final check for any agent with a git pre-push hook:

```bash
vibeissue guardrails check   # exit 1 if verification fails
```

## Commands

```bash
vibeissue guardrails init [--python CMD] [--force]
vibeissue guardrails detect
vibeissue guardrails check
vibeissue guardrails status
vibeissue show N
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Every edit is blocked | The agent skipped the plan: ask it to run `/next N` or to write `.claude/task/PLAN.md` first |
| `python: command not found` in hooks | Re-run `vibeissue guardrails init --python python3 --force` (or `py -3` on Windows) |
| Verification fails on something unrelated | Fix it on `main` first, or set `verify_commands` explicitly |
| Limits too strict | Raise them in `.claude/guardrails.json` — or split the issue |
| Want to disable temporarily | Start Claude Code with hooks disabled, or rename `.claude/settings.json` |
