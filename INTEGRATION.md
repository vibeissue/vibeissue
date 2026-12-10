# Integrazione Guardrails in vibeissue — guida operativa

Questo pacchetto contiene tutto il necessario per portare i guardrail in **vibeissue 0.2.0**. I percorsi rispecchiano quelli del repo `vibeissue/vibeissue`: estrai lo zip nella root del repo, poi controlla le differenze con `git diff` prima del commit.

## Mappa dei file

### Nuovi

| File | Cosa contiene |
|---|---|
| `evolutive/guardrails.md` | **Spec completa**: architettura, CLI, config, fasi, test, rischi, DoD |
| `evolutive/guardrails-issues.md` | 9 issue pronte da creare su GitHub, in ordine di dipendenza |
| `docs/en/agent/guardrails.md` | Guida utente EN |
| `docs/it/agent/guardrails.md` | Guida utente IT |
| `CHANGELOG.md` | Voce 0.2.0 (il repo non aveva un changelog) |
| `marketing/Guardrails_Launch.md` | Piano di lancio: thread X, LinkedIn, Dev.to, Reddit, HN |
| `src/vibeissue/skeleton/.claude/hooks/*.py` | Hook **già testati**: `common`, `guard_edit`, `guard_bash`, `verify_gate`, `detect`, `pysyntax` |
| `src/vibeissue/skeleton/.claude/guardrails.json` | Config di default |
| `src/vibeissue/skeleton/.claude/settings.json` | Registrazione hook con placeholder `{{PYTHON}}` |
| `src/vibeissue/skeleton/.claude/task/.gitignore` | Esclude piano e contatore tentativi |
| `src/vibeissue/skeleton/.claude/i18n/{en,it}/…` | `GUARDRAILS.md`, `LESSONS.md`, `commands/next.md`, `task/PLAN.template.md` |

### Modificati (sezioni aggiunte, nulla rimosso)

| File | Modifica |
|---|---|
| `README.md` | Sezione "Guardrails for Claude Code" + 2 righe nella tabella Structure |
| `AGENTS.md` + `src/vibeissue/skeleton/AGENTS.md` | Sezione "Work loop": stesso flusso come regole testuali per **tutti** gli agenti |
| `CLAUDE.md` + `src/vibeissue/skeleton/CLAUDE.md` | Sezione "Guardrails (optional, recommended)" |
| `docs/en/platforms/claude-code.md` | Sezione Guardrails + 2 righe di troubleshooting |
| `docs/it/platforms/claude-code.md` | Idem in italiano |

## Modifiche non-markdown da fare (non incluse)

Sono codice: le trovi come issue in `evolutive/guardrails-issues.md`.

1. **`mkdocs.yml`**: nel `nav`, sotto `Agent workflow`, aggiungi `- agent/guardrails.md`; in `nav_translations` della lingua `it` aggiungi `Guardrails: Guardrail`.
2. **`src/vibeissue/github_issue.py`** (+ le copie in `scripts/` e `skeleton/scripts/`): comando `show N` (issue 01).
3. **`src/vibeissue/guardrails.py`**: `init | detect | check | status` (issue 04-05). Per `detect` e `check` riusa direttamente `skeleton/.claude/hooks/detect.py` e `verify_gate.py`, senza duplicare la logica.
4. **`src/vibeissue/adopt.py`**: flag `--guardrails` (issue 06). Attenzione: `COPY_PATHS` **non** deve includere `.claude/`.
5. **`pyproject.toml`** e **`src/vibeissue/__init__.py`**: versione `0.2.0`. `package-data` (`skeleton/**/*`) copre già i nuovi file, ma va verificato che `.claude/` e i file nascosti finiscano nella wheel.

## Cosa è già verificato e cosa no

**Verificato** (Linux, Python 3.13, simulando l'input JSON degli hook):
- blocco delle modifiche senza piano, fuori piano e su file protetti
- blocco dei comandi bash pericolosi
- gate allo stop: sintassi rotta, test rossi, criteri non spuntati, file extra; `__pycache__` ignorato
- piani in italiano e in inglese
- rilevamento dei comandi per Python con e senza test, Node, Jekyll e progetto vuoto

**Non ancora verificato**:
- dentro una sessione reale di Claude Code (formato JSON e exit code seguono la documentazione degli hook, ma vanno provati dal vivo)
- su Windows: espansione di `$CLAUDE_PROJECT_DIR` nel comando hook e `python` vs `py`
- su macOS

Questi controlli sono nei criteri dell'issue 08 (release).

## Ordine consigliato

1. Estrai lo zip nel repo e rivedi con `git diff`.
2. Commit della sola documentazione e dello skeleton (`docs: guardrails spec and skeleton`).
3. Fai creare le issue all'agente: *«Crea le issue da evolutive/guardrails-issues.md»*.
4. **Dogfooding**: installa i guardrail nel repo vibeissue stesso, copiando a mano `skeleton/.claude/` → `.claude/`, sostituendo `{{PYTHON}}` e copiando i file della lingua scelta da `i18n/`. Poi lavora le issue con `/next 1`, `/next 2`, … Usare i guardrail per costruire i guardrail è il test più onesto, e materiale per il lancio.
5. Release 0.2.0 e lancio (`marketing/Guardrails_Launch.md`).
