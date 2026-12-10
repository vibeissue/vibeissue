# Agent instructions — GitHub Issues (vibeissue)

Use this file with **any AI coding agent** on **Windows, macOS, or Linux** that can read repository instructions and run shell commands (Cursor, Claude Code, GitHub Copilot, Windsurf, Cline, Gemini CLI, Codex CLI, Continue, Aider, custom bots).

## Source of truth

For **bugs**, **enhancements**, and **sprint tasks**, prefer **GitHub Issues** via:

```bash
python scripts/github_issue.py <command>
```

**Run the script yourself.** Do not ask the user to paste commands manually if the token is configured.

Repository slug: `.env` (`GITHUB_REPO`), `tracker/github_repo`, or environment variable.

Token resolution order:
1. `.env` at repo root (`GITHUB_TOKEN=...`)
2. `GITHUB_TOKEN` in the process environment (session / inherited OS var)
3. `.secrets/github_token` (gitignored)
4. **Windows only:** user environment variables (registry — fallback)

Full guides: [vibeissue.github.io/docs](https://vibeissue.github.io/docs/) (EN) · [vibeissue.github.io/docs/it](https://vibeissue.github.io/docs/it/) (IT)

## When the user reports a problem or asks for work

1. **Check** for an existing issue (`list` or search by title / Legacy ID).
2. **Create** an issue with `create` (or import from manifest for known legacy items).
3. **Do not** create scattered markdown files only to track open bugs — use GitHub Issues.
4. Detailed plans in `docs/` stay as **specification**; operational status lives on GitHub.

## Work loop (one issue at a time)

When the user asks you to work on an issue (*«lavora sulla #12»*, *"fix #12"*):

1. `vibeissue show N` (or `python scripts/github_issue.py show N`) — read body and comments.
2. Read `LESSONS.md` if present.
3. Write a short plan **before editing**: goal, files you will touch, acceptance criteria. If `.claude/task/PLAN.template.md` exists, use it as `.claude/task/PLAN.md`.
4. Touch **only** the planned files. No refactors or renames outside the issue.
5. Failing test first, then the smallest fix.
6. Run the project's tests/lint/build before saying you're done. If `.claude/hooks/detect.py` exists, it prints the commands.
7. If you fixed a mistake you could repeat, add one line to `LESSONS.md`.
8. Commit with `Fixes #N`, then comment on the issue: what changed, how it was verified.

If the issue is ambiguous, ask with `comment N` and stop: don't invent requirements.

> **Claude Code:** if `.claude/GUARDRAILS.md` exists, these rules are **enforced by hooks** — blocked actions must not be worked around. Use `/next N`.

## Commits and PRs

Reference the issue in commits that fix it:

```
Fixes #123
```

Or `Closes #123` / `Refs #123` for partial work.

## Label conventions

| Label | Use |
|-------|-----|
| `bug` | Wrong behavior or regression |
| `enhancement` | Product improvement, not a bug |
| `task` | Planned sprint work |
| `documentation` | Docs only |
| `priority-high` / `priority-medium` / `priority-low` | Urgency |
| `area-frontend` | UI, UX, client |
| `area-backend` | API, services, server logic |
| `area-infra` | CI/CD, Docker, deploy |
| `area-docs` | README, guides, site |
| `imported` | Migrated from a legacy local tracker |

For imported issues, include **`Legacy ID:`** in the body (e.g. `BUG-001`) and a link to the local markdown file.

## Useful commands

```bash
python scripts/github_issue.py labels --apply
python scripts/github_issue.py import --dry-run
python scripts/github_issue.py import --apply
python scripts/github_issue.py create "Title" --labels bug,area-frontend --body "..."
python scripts/github_issue.py edit N --title "..." --body "..." --labels task,priority-low
python scripts/github_issue.py list
python scripts/github_issue.py comment N --body "..."
python scripts/github_issue.py close N
python scripts/github_issue.py close-batch 1 2 3 --reason "..."
```

## Natural language (IT / EN)

| User says | Agent does |
|-----------|------------|
| *«Apri issue per…»* / *"Open an issue for…"* | `create` with appropriate labels |
| *«Traccia bug…»* / *"Track this bug…"* | check duplicates, then `create` |
| *«Elenca le issue aperte»* / *"List open issues"* | `list` |
| *«Modifica issue #N…»* / *"Edit issue #N…"* | `edit N` with `--title` / `--body` / `--labels` |
| *«Commenta issue #N…»* | `comment N` |
| *«Chiudi issue #N»* | `close N` |
