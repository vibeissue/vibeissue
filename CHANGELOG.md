# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · Versioning: [SemVer](https://semver.org/).

## [0.2.0] — unreleased

### Added
- **Guardrails for Claude Code** (opt-in): hooks that enforce a plan-first, scoped, verified workflow.
  - `vibeissue guardrails init [--python CMD] [--lang en|it] [--force]` — installs hooks, config and templates; merges `.claude/settings.json` without removing user hooks; adds `@.claude/GUARDRAILS.md` to `CLAUDE.md`.
  - `vibeissue guardrails detect` — shows auto-detected verification commands (Python, Node, Jekyll, Go, Rust, .NET, PHP).
  - `vibeissue guardrails check` — runs the verification gate outside Claude Code (CI / git pre-push).
  - `vibeissue guardrails status` — installation state, file versions, active plan.
  - `/next <issue>` slash command: issue → plan → test → fix → verify → lesson → PR.
  - `LESSONS.md` project memory read by the agent before each issue.
- `vibeissue show N` — print an issue with labels, body and comments (no `gh` needed).
- `vibeissue-adopt --guardrails` — adopt and install guardrails in one step.
- `AGENTS.md`: "Work loop" section with the same workflow as written rules for every agent.
- Docs: `agent/guardrails.md` (EN/IT), guardrails section in the Claude Code platform page.

### Unchanged
- No new runtime dependencies (stdlib only).
- Standard `vibeissue-adopt` without `--guardrails` behaves exactly as in 0.1.0.

## [0.1.0]

- First PyPI release: stdlib GitHub Issues CLI, `vibeissue-adopt`, multi-agent instruction files, issue templates, MkDocs IT/EN.
