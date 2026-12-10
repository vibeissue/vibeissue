# vibeissue

**GitHub Issues from AI agent chat — for vibe coders.**

Works on **Windows, macOS, and Linux** with **Cursor, Claude Code, GitHub Copilot, Windsurf, Cline, Gemini CLI, Codex CLI**, and any agent that can read repo instructions and run shell commands.

---

## IT — Perché esiste

Stai sviluppando con **vibe coding** (LLM, iterazione rapida) e perdi il filo di bug, task e idee sparse in chat? **vibeissue** collega **qualsiasi agente AI** all'**issue tracker ufficiale su GitHub**: l'agente crea e aggiorna issue con un comando Python, senza `gh` CLI e senza script PowerShell.

- CLI stdlib (`urllib`) — **Windows, macOS, Linux**
- Token da env, `.env`, `.secrets/` (su Windows anche lettura opzionale da registry)
- **Regole agente multi-piattaforma** — Cursor, Claude Code, Copilot, e altro via `AGENTS.md`
- Template issue GitHub generici (bug, evolutiva, task)
- `adopt.py` per copiare tutto in un progetto esistente in un colpo solo

**Guide:** [vibeissue.github.io/docs/it](https://vibeissue.github.io/docs/it/) (MkDocs IT/EN) · **Sito:** [vibeissue.github.io](https://vibeissue.github.io)

---

## EN — Why it exists

You ship with **vibe coding** (LLMs, fast iteration) and lose track of bugs and tasks buried in chat? **vibeissue** wires **any AI agent** to **GitHub Issues**: the agent creates and updates issues via a Python CLI — no `gh` CLI, no PowerShell scripts.

- Stdlib CLI — **Windows, macOS, Linux**
- Token from env, `.env`, `.secrets/` (on Windows, optional registry read for IDE terminals)
- **Multi-platform agent rules** — Cursor, Claude Code, Copilot, and more via `AGENTS.md`
- Generic GitHub issue templates
- `adopt.py` to copy the skeleton into any repo

**Guides:** [vibeissue.github.io/docs](https://vibeissue.github.io/docs/) (MkDocs IT/EN) · **Marketing site:** [vibeissue.github.io](https://vibeissue.github.io)

---

## Quick start

### Install from PyPI (CLI)

```bash
pip install vibeissue
vibeissue --help
vibeissue-adopt --target ../my-repo --repo myorg/my-app
```

Run `vibeissue` from a project that already has the skeleton (`tracker/`, `AGENTS.md`, …), or adopt first.

### 1. GitHub token

Create a Personal Access Token with **Issues: read & write** on your repo.

Set `GITHUB_TOKEN` in your environment (see [token guide](https://vibeissue.github.io/docs/getting-started/token/) for Windows, macOS, and Linux), or use `.secrets/github_token` (one line, gitignored).

### 2. Repository slug

```bash
python -c "from pathlib import Path; Path('tracker/github_repo').write_text('myorg/my-app\n')"
```

Or in `.env`:

```
GITHUB_REPO=myorg/my-app
GITHUB_TOKEN=github_pat_...
```

### 3. Labels + first issue

```bash
python scripts/github_issue.py labels --apply
python scripts/github_issue.py create "Test issue from vibe tracker" --labels task
python scripts/github_issue.py list
```

### 4. Adopt into another project

```bash
python scripts/adopt.py --target ../my-repo --repo myorg/my-app
```

### 5. Wire your AI agent

| Platform | Instruction file |
|----------|------------------|
| Cursor | `.cursor/rules/github-issues.mdc` |
| Claude Code | `CLAUDE.md` + `AGENTS.md` |
| GitHub Copilot | `.github/copilot-instructions.md` + `AGENTS.md` |
| Other | See [docs](https://vibeissue.github.io/docs/platforms/overview/) |

### 6. Optional: SSL / corporate proxy

If you see certificate errors toward `api.github.com` (common on Windows with corporate AV):

```bash
pip install -r requirements-optional.txt
```

### 7. Documentation (MkDocs IT/EN)

```bash
pip install -r docs/requirements.txt
mkdocs serve
```

Publish to [vibeissue.github.io/docs](https://vibeissue.github.io/docs/): `python scripts/publish_docs.py`

---

## Guardrails for Claude Code (new in 0.2.0)

**IT** — vibeissue porta il lavoro all'agente; i guardrail controllano *come* lo esegue. Con gli hook di Claude Code l'agente non può modificare codice senza un piano, toccare file fuori dallo scope dell'issue o dichiarare "fatto" con test rossi. I comandi di verifica (test, lint, build) vengono rilevati in automatico dal tipo di progetto.

**EN** — vibeissue brings work to the agent; guardrails control *how* it's done. Using Claude Code hooks, the agent cannot edit code without a plan, touch files outside the issue's scope, or claim "done" with failing tests. Verification commands (test, lint, build) are detected automatically from your project type.

```bash
vibeissue guardrails init        # in your project root
```

Then in Claude Code:

```
/next 42
```

`issue → plan → scoped edits → automatic verification → lesson → PR "Closes #42"`

| Blocked when | |
|---|---|
| Editing without `.claude/task/PLAN.md` | plan first |
| Editing a file not listed in the plan | no scope creep |
| Stopping with failing tests / unchecked criteria / huge diff | no fake "done" |
| `push --force`, `reset --hard`, `rm -rf`, editing hooks or `.env` | no destructive moves |

Other agents (Cursor, Copilot, …) get the same workflow as written rules in `AGENTS.md`; `vibeissue guardrails check` can enforce the final verification as a git pre-push hook.

Docs: [Guardrails](https://vibeissue.github.io/docs/agent/guardrails/) · [Guardrail (IT)](https://vibeissue.github.io/docs/it/agent/guardrails/)

---

## Structure

| Path | Role |
|------|------|
| `scripts/github_issue.py` | CLI: list, create, comment, close, labels, import |
| `scripts/adopt.py` | Copy skeleton into another repo |
| `tracker/` | Labels, manifest, repo slug config |
| `.github/ISSUE_TEMPLATE/` | GitHub web forms |
| `AGENTS.md` | Universal agent instructions |
| `CLAUDE.md` | Claude Code pointer |
| `.cursor/rules/github-issues.mdc` | Cursor rule (`alwaysApply`) |
| `.github/copilot-instructions.md` | GitHub Copilot workspace instructions |
| `docs/en/`, `docs/it/` | MkDocs sources (published to vibeissue.github.io/docs/) |
| `mkdocs.yml` | MkDocs + i18n config |
| `src/vibeissue/guardrails.py` | `vibeissue guardrails init/detect/check/status` |
| `src/vibeissue/skeleton/.claude/` | Guardrail hooks, config and agent templates (EN/IT) |

---

## Origin

Extracted and generalized from the [Qwibo](https://github.com/qwibo/qwibo) project tracker. MIT licensed — Antonio Trento, 2026.

Repository: [github.com/vibeissue/vibeissue](https://github.com/vibeissue/vibeissue)
