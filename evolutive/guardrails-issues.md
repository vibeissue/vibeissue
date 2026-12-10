# Guardrails — backlog issue

Issue pronte da creare su GitHub per implementare [guardrails.md](guardrails.md). Ordinate per dipendenza: ognuna è piccola abbastanza da passare i limiti di diff dei guardrail stessi.

Per crearle tutte, chiedi al tuo agente nel repo vibeissue:

> *«Crea su GitHub le issue di evolutive/guardrails-issues.md, una per sezione: titolo `[Guardrails] <titolo sezione>`, label indicate, corpo = testo della sezione. Prima controlla che non esistano già.»*

L'agente userà `python scripts/github_issue.py create ... --labels ... --body-file ...` come da `AGENTS.md`.

---

## 01 · `vibeissue show N`

**Labels:** `enhancement`, `area-backend`, `priority-high`

Serve a `/next` per leggere un'issue senza `gh` CLI.

- Output: numero, titolo, stato, label, autore, body, commenti (autore + testo), in testo semplice
- Opzione `--json` per output strutturato
- Errore chiaro se l'issue non esiste o è una PR

**Criteri di accettazione**
- [ ] `vibeissue show 1` stampa titolo, label, body e commenti
- [ ] `--json` produce JSON valido
- [ ] Test con risposta API mockata
- [ ] Aggiornati `scripts/github_issue.py`, `src/vibeissue/github_issue.py` e `skeleton/scripts/github_issue.py`
- [ ] Documentato in `docs/en|it/cli/commands.md` e in `AGENTS.md`

---

## 02 · Skeleton guardrails

**Labels:** `enhancement`, `area-backend`, `priority-high`

Aggiungere in `src/vibeissue/skeleton/.claude/` hook, config e template, come da spec (sezione *File installati*).

**Criteri di accettazione**
- [ ] File presenti nello skeleton e inclusi nella wheel (`python -m build` + ispezione)
- [ ] Ogni file ha l'header `vibeissue-guardrails: <versione>`
- [ ] `settings.json` usa il placeholder `{{PYTHON}}`
- [ ] `GUARDRAILS.md`, `commands/next.md`, `task/PLAN.template.md` in versione EN e IT (es. `skeleton/.claude/i18n/en/…`, `…/it/…`)
- [ ] Gli hook riconoscono le sezioni del piano in entrambe le lingue
- [ ] Hook solo stdlib, compatibili con Python 3.10

---

## 03 · Test degli hook

**Labels:** `task`, `area-backend`, `priority-high`

Test unitari per `guard_edit`, `guard_bash`, `verify_gate`, `detect` in `tests/test_guardrails_hooks.py`, con repo git temporaneo e JSON su stdin via `subprocess`.

**Criteri di accettazione**
- [ ] Tutti i casi elencati nella spec, sezione *Test*
- [ ] Passano su Windows, macOS e Linux

---

## 04 · `vibeissue guardrails init`

**Labels:** `enhancement`, `area-backend`, `priority-high`

Nuovo modulo `src/vibeissue/guardrails.py` e sottocomando `guardrails`.

- Copia i file dallo skeleton
- Sostituisce `{{PYTHON}}` (`python` su Windows, `python3` altrove, `--python` per forzarlo)
- Merge di `.claude/settings.json`: aggiunge gli hook vibeissue senza rimuovere quelli esistenti e senza duplicarli
- Aggiunge `@.claude/GUARDRAILS.md` a `CLAUDE.md` se manca (crea `CLAUDE.md` se non esiste)
- Crea `LESSONS.md` se manca
- `--force` aggiorna hook e template ma mai `guardrails.json`, `LESSONS.md` e `CLAUDE.md`

**Criteri di accettazione**
- [ ] Idempotente: due esecuzioni → stesso risultato
- [ ] Hook utente preesistenti conservati
- [ ] Test con `settings.json` assente, vuoto, con altri hook

---

## 05 · `guardrails detect | check | status`

**Labels:** `enhancement`, `area-backend`, `priority-medium`

- `detect`: stampa comandi e note
- `check`: esegue la logica di `verify_gate` fuori da Claude Code, exit 0/1, output leggibile
- `status`: installato sì/no, versione file vs pacchetto, piano attivo, tentativi

**Criteri di accettazione**
- [ ] `check` usabile come pre-push hook git (documentato)
- [ ] `status` segnala file obsoleti

---

## 06 · `vibeissue-adopt --guardrails`

**Labels:** `enhancement`, `area-backend`, `priority-medium`

Dopo l'adozione standard, chiama `guardrails.init(target)`.

**Criteri di accettazione**
- [ ] Senza flag il comportamento è invariato
- [ ] Con flag, output finale con i prossimi passi dei guardrail

---

## 07 · Documentazione

**Labels:** `documentation`, `area-docs`, `priority-medium`

- `docs/en/agent/guardrails.md`, `docs/it/agent/guardrails.md`
- Sezione guardrails in `docs/en|it/platforms/claude-code.md`
- `mkdocs.yml`: nav `Agent workflow → agent/guardrails.md` + traduzione `Guardrails: Guardrail`
- README, AGENTS.md, CLAUDE.md, CHANGELOG

**Criteri di accettazione**
- [ ] `mkdocs build --strict` senza warning
- [ ] Pubblicato con `scripts/publish_docs.py`

---

## 08 · Release 0.2.0

**Labels:** `task`, `area-infra`, `priority-medium`

**Criteri di accettazione**
- [ ] Versione aggiornata in `pyproject.toml` e `src/vibeissue/__init__.py`
- [ ] Test end-to-end manuale in Claude Code su un repo di prova (Python e Node), **incluso Windows**
- [ ] Wheel installata in un venv pulito: `vibeissue guardrails init` funziona
- [ ] Pubblicata su PyPI
- [ ] Annuncio (vedi `marketing/Guardrails_Launch.md`)

---

## 09 · (Fase 2) `vibeissue pr-create`

**Labels:** `enhancement`, `area-backend`, `priority-low`

Creare PR via API REST (`POST /repos/{owner}/{repo}/pulls`) per eliminare la dipendenza da `gh` in `/next`.

**Criteri di accettazione**
- [ ] `vibeissue pr-create --head issue-12 --title "..." --body "Closes #12"` restituisce l'URL della PR
- [ ] Base di default = branch di default del repo
- [ ] Errore chiaro se il token non ha il permesso *Pull requests: write*
- [ ] `/next` aggiornato
