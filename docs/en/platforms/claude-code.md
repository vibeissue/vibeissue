# Claude Code

Claude Code (VS Code extension, CLI, or desktop) reads **`CLAUDE.md`** and **`AGENTS.md`** from the repository root.

## Setup

1. Run [adopt](../getting-started/adopt.md) — copies `CLAUDE.md` and `AGENTS.md`.
2. Open the **repository root** in VS Code (not a parent folder).
3. Install Claude Code extension or use the CLI.
4. Set `GITHUB_TOKEN` ([token guide](../getting-started/token.md)).

## Verify

Ask: *"Create a GitHub issue titled [Bug] Test from Claude"* — Claude should execute the Python script.

## Guardrails (recommended)

Claude Code supports **hooks**, so vibeissue can *enforce* a disciplined workflow instead of only describing it:

```bash
vibeissue guardrails init
```

Then run `/next 42` in Claude Code. The agent must write a plan, may edit only the planned files, and cannot stop until tests, lint and build pass. See [Guardrails](../agent/guardrails.md).

## VS Code tips

- Shell commands run from integrated terminal inherit user env vars after IDE restart.
- If Claude asks you to run commands manually, remind it to follow **AGENTS.md**.

## Optional project memory

Add to Claude project settings:

> For bugs and tasks, use `python scripts/github_issue.py` per AGENTS.md. GitHub Issues is the source of truth.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Wrong working directory | Open repo root where `scripts/` lives |
| Agent doesn't run script | Ensure `AGENTS.md` is in context |
| Token missing | Restart VS Code after env var change |
| Every edit is blocked | Guardrails active and no plan yet: use `/next N` |
| Hook error `python: not found` | `vibeissue guardrails init --python python3 --force` |
