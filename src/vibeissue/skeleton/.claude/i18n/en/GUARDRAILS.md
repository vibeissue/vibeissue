<!-- vibeissue-guardrails: 0.2.0 -->
# Guardrails — working rules

This project has **active** guardrails (hooks in `.claude/hooks/`). If an action is BLOCKED, read the message and comply. Do not try to work around it with other commands.

## The loop
1. One issue at a time: `/next <number>`.
2. **Plan first** in `.claude/task/PLAN.md` (from `PLAN.template.md`), then code. Edits are rejected without a plan.
3. Touch **only** the files listed under `## Files`. If you need another one, add it to the plan and explain why under `## Notes`.
4. **Failing test first**, then the smallest fix.
5. You are done only when verification passes and every acceptance criterion is checked `[x]`. The stop gate enforces this.
6. When you fix a mistake you could repeat, add **one** line to `LESSONS.md`.

## Before you start
- Read `LESSONS.md`: these are mistakes already made in this repo.
- Verification commands are detected automatically and shown at session start. To see them again: `python .claude/hooks/detect.py`.

## Don't
- No refactors, renames, reformatting or "improvements" outside the issue.
- No new dependencies without asking.
- Don't edit existing tests to make them pass unless the plan says so and explains why.
- Don't touch hooks, `.claude/settings.json`, `.claude/guardrails.json`, `.env`, CI.
- No commented-out code, debug prints or TODOs left in the diff.

## When to stop and ask
- The issue is ambiguous or its criteria cannot be verified.
- The work needs more files or lines than the limits in `guardrails.json`: propose splitting the issue.
- After too many failed attempts the gate lets you stop: write `## Blocked` in the plan with cause and hypotheses, then stop.
