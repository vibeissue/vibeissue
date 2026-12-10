# Evolutiva: Guardrails per agenti di coding (Claude Code)

> Stato: proposta · Target: vibeissue **0.2.0** · Owner: Antonio Trento

## Obiettivo

Oggi vibeissue porta il lavoro all'agente (issue su GitHub) ma non controlla **come** l'agente lo esegue. Nel vibe coding questo è il punto in cui si perde più tempo: l'agente esce dallo scope, tocca file non richiesti, dichiara "fatto" con i test rossi, rifà gli stessi errori.

Questa evolutiva aggiunge un modulo **guardrails** che trasforma il flusso in:

```
issue GitHub → piano → codice nello scope → verifica automatica → lezione → PR che chiude l'issue
```

I guardrail sono **imposti da hook**, non chiesti con istruzioni testuali: se l'agente viola una regola, l'azione viene bloccata e gli viene spiegato perché.

## Non-obiettivi

- Non sostituire CI, code review o branch protection.
- Non supportare in v0.2.0 agenti diversi da Claude Code per la parte *imposta* (gli altri ricevono solo regole testuali in `AGENTS.md`).
- Non introdurre dipendenze: tutto resta **stdlib Python**, come il resto di vibeissue.
- Non modificare il comportamento della CLI issue esistente.

## Valore per l'utente

| Problema | Guardrail |
|---|---|
| L'agente inizia a scrivere codice senza aver capito l'issue | Nessuna modifica senza `.claude/task/PLAN.md` compilato |
| Refactoring e "pulizie" non richieste | Modifiche consentite solo ai file dichiarati nel piano |
| "Fatto!" con test rossi o build rotta | Stop bloccato finché la verifica non passa |
| Diff enormi impossibili da rivedere | Limite configurabile di righe e file cambiati |
| L'agente disattiva i controlli o tocca segreti | Hook, config e `.env` protetti |
| Comandi distruttivi | `push --force`, `reset --hard`, `rm -rf`… bloccati |
| Stessi errori ripetuti | `LESSONS.md` letto a inizio task, aggiornato a ogni errore |
| Loop infinito di tentativi | Dopo N verifiche fallite l'agente si ferma e segna il task come bloccato |

## Architettura

### File installati nel progetto utente

```
<progetto>/
├── CLAUDE.md                      # + riga "@.claude/GUARDRAILS.md" (aggiunta idempotente)
├── LESSONS.md                     # memoria degli errori, una riga per lezione
└── .claude/
    ├── GUARDRAILS.md              # regole di lavoro per l'agente
    ├── guardrails.json            # configurazione (unico file da toccare per l'utente)
    ├── settings.json              # registrazione hook (merge se esiste già)
    ├── commands/
    │   └── next.md                # slash command /next <issue>
    ├── hooks/
    │   ├── common.py              # utility condivise
    │   ├── detect.py              # rilevamento automatico comandi di verifica
    │   ├── pysyntax.py            # controllo sintassi Python senza dipendere dalla shell
    │   ├── guard_edit.py          # PreToolUse: Edit|Write|MultiEdit|NotebookEdit
    │   ├── guard_bash.py          # PreToolUse: Bash
    │   └── verify_gate.py         # Stop
    └── task/
        ├── .gitignore             # PLAN.md, .attempts
        └── PLAN.template.md
```

### Sorgente nel pacchetto

Tutti i file sopra vivono in `src/vibeissue/skeleton/.claude/` (già incluso come package data via `skeleton/**/*` e `MANIFEST.in`). I file testuali per l'agente esistono in due lingue e `init` copia quella scelta nella posizione finale:

```
skeleton/.claude/
├── guardrails.json · settings.json · hooks/* · task/.gitignore   # neutri, copiati così come sono
└── i18n/{en,it}/
    ├── GUARDRAILS.md          → .claude/GUARDRAILS.md
    ├── LESSONS.md             → LESSONS.md (solo se non esiste)
    ├── commands/next.md       → .claude/commands/next.md
    └── task/PLAN.template.md  → .claude/task/PLAN.template.md
```

`adopt.py` **non** deve copiare `skeleton/.claude/` con l'adozione standard: i guardrail sono opt-in. Nessuna modifica a `pyproject.toml` oltre alla versione e al nuovo entry point (vedi CLI).

Nuovo modulo: `src/vibeissue/guardrails.py`, che gestisce install, check, detect e status.

### Hook

| Hook Claude Code | Script | Blocca se |
|---|---|---|
| `SessionStart` | `detect.py` | Non blocca: stampa i comandi di verifica rilevati nel contesto dell'agente |
| `PreToolUse` `Edit\|Write\|MultiEdit\|NotebookEdit` | `guard_edit.py` | file protetto · piano assente · `## Obiettivo` vuoto · `## File` vuoto · file non elencato nel piano |
| `PreToolUse` `Bash` | `guard_bash.py` | comando contiene un pattern di `blocked_bash` |
| `Stop` | `verify_gate.py` | verifica fallita · criteri di accettazione non spuntati · file fuori piano · diff oltre i limiti |

Contratto Claude Code: l'hook legge JSON da stdin; **exit 2** blocca l'azione e il testo su stderr viene mostrato all'agente; exit 0 lascia passare.

### Rilevamento automatico della verifica (`detect.py`)

Con `"verify_commands": "auto"` (default), i comandi vengono dedotti dai file del progetto:

| Segnale | Comandi |
|---|---|
| file `.py` / `pyproject.toml` / `requirements.txt` | `pysyntax.py` (controllo sintassi con `compile()`, salta `.venv`, `node_modules`…, non scrive `__pycache__`) |
| + test presenti (`tests/`, `test_*.py`, `*_test.py`) | `python -m pytest -q` (o `unittest discover` se pytest manca) |
| + `[tool.ruff]` o `ruff.toml` e `ruff` installato | `ruff check .` |
| `package.json` | script presenti tra `lint`, `typecheck`, `type-check`, `check`, `test`, `build` (salta il test di default di npm e gli script `--watch`; usa pnpm/yarn se c'è il lockfile) |
| `_config.yml` + `Gemfile` | `bundle exec jekyll build --quiet` |
| `go.mod` | `go vet ./...`, `go test ./...` |
| `Cargo.toml` | `cargo check -q`, `cargo test -q` |
| `*.sln` / `*.csproj` | `dotnet build`, `dotnet test` |
| `composer.json` con script `test` | `composer test` |

I comandi il cui eseguibile non è installato vengono saltati con una nota. Se non si trova nulla, si controllano solo piano e diff.

### Configurazione `.claude/guardrails.json`

| Chiave | Tipo | Default | Significato |
|---|---|---|---|
| `verify_commands` | `"auto"` \| lista | `"auto"` | Comandi di verifica |
| `max_changed_lines` | int | 400 | Righe cambiate max rispetto a `HEAD` (file nuovi inclusi) |
| `max_changed_files` | int | 12 | File cambiati max |
| `max_verify_attempts` | int | 4 | Dopo N stop bloccati, l'agente può fermarsi ma deve scrivere `## Bloccato` nel piano |
| `always_allowed` | glob[] | `PLAN.md`, `LESSONS.md` | Sempre modificabili |
| `protected` | glob[] | hook, settings, guardrails.json, `.env*`, `.git/**` | Mai modificabili |
| `ignore_changes` | glob[] | `*.log`, `dist/**`, `build/**`, `node_modules/**` | Esclusi dal conteggio del diff |
| `blocked_bash` | string[] | vedi template | Sottostringhe vietate nei comandi shell (case-insensitive) |

### Formato del piano (`PLAN.md`)

Sezioni lette dagli hook, accettate in **italiano o inglese**: `## Obiettivo`/`## Goal` (non vuota, senza `TODO`), `## File`/`## Files` (lista `- path` o glob), `## Criteri di accettazione`/`## Acceptance criteria` (checkbox `- [ ]` / `- [x]`). Lo skeleton contiene `PLAN.template.md` in entrambe le lingue; `init --lang en|it` (default `en`) sceglie quale copiare, insieme a `GUARDRAILS.md` e `commands/next.md`. Le altre sezioni (`Issue`, `Fuori scope`, `Passi`, `Note`, `Bloccato`) sono per l'agente e per l'umano.

## CLI

### Nuovi comandi

```bash
vibeissue guardrails init [--target DIR] [--python CMD] [--lang en|it] [--force]
vibeissue guardrails detect [--target DIR]
vibeissue guardrails check  [--target DIR]
vibeissue guardrails status [--target DIR]
vibeissue-adopt --target DIR --repo owner/name --guardrails
vibeissue show N            # nuovo: titolo, label, stato, body e commenti di un'issue
```

| Comando | Cosa fa |
|---|---|
| `guardrails init` | Copia i file, fa il **merge** di `.claude/settings.json` (non sovrascrive hook esistenti dell'utente), aggiunge `@.claude/GUARDRAILS.md` a `CLAUDE.md` se manca, crea `LESSONS.md` se manca. Idempotente. |
| `guardrails detect` | Stampa i comandi di verifica rilevati e le note |
| `guardrails check` | Esegue la stessa logica di `verify_gate.py` fuori da Claude Code (utile in CI o come pre-push) ed esce con 0/1 |
| `guardrails status` | Mostra se i guardrail sono installati, la versione dei file, il piano attivo e i tentativi |
| `--guardrails` su adopt | Esegue `guardrails init` dopo l'adozione |
| `show N` | Serve a `/next` per leggere l'issue **senza `gh`** (coerente con la filosofia di vibeissue) |

### Interprete Python negli hook

`settings.json` è condiviso nel repo ma l'interprete cambia tra macchine. Regola:

- default `python` su Windows e `python3` su macOS/Linux, scelto al momento di `init`;
- `--python` per forzarlo (es. `py -3`, `.venv/bin/python`);
- flag `-B` sempre presente, per non sporcare il repo con `__pycache__`.

### Versioning dei file installati

Ogni file copiato porta in testa `vibeissue-guardrails: <versione>`. `status` confronta con la versione del pacchetto e suggerisce `init --force` se obsoleti. I file che l'utente personalizza (`guardrails.json`, `LESSONS.md`, `CLAUDE.md`) **non vengono mai sovrascritti**, nemmeno con `--force`.

## Fasi

### Fase 1 — MVP (0.2.0)
- [ ] Hook, template e config nello skeleton
- [ ] `vibeissue show N`
- [ ] `vibeissue guardrails init|detect|check|status`
- [ ] `vibeissue-adopt --guardrails`
- [ ] Merge sicuro di `settings.json`
- [ ] Docs EN/IT, README, CHANGELOG

### Fase 2 — PR senza gh (0.3.0)
- [ ] `vibeissue pr-create --head BRANCH --title ... --body ...` via API REST (token con *Pull requests: write*)
- [ ] `/next` usa `pr-create` invece di `gh`

### Fase 3 — Altri agenti (da valutare)
- [ ] Verificare quali agenti offrono hook bloccanti (es. Cursor) e, se compatibili, adapter dedicati
- [ ] Fino ad allora: guardrail solo testuali in `AGENTS.md` + `guardrails check` come pre-push hook git, che vale per **qualsiasi** agente

## Test

- [ ] `guard_edit`: piano assente, obiettivo vuoto, file vuoti, file fuori piano, glob, file protetto, path assoluti Windows e POSIX
- [ ] `guard_bash`: pattern bloccati, case-insensitive, comandi leciti
- [ ] `verify_gate`: nessuna modifica → passa; test rosso → blocca; criteri non spuntati → blocca; diff oltre limite → blocca; `__pycache__` ignorato; contatore tentativi e reset
- [ ] `detect`: un fixture per tipo di progetto (Python con e senza test, Node, Jekyll, Go, vuoto), path con "env" nel nome non esclusi per errore
- [ ] I comandi rilevati funzionano **eseguiti via shell** (`shell=True`), non solo chiamati direttamente: niente backslash o regex nei comandi generati
- [ ] `init`: idempotente, merge `settings.json` con hook preesistenti, `CLAUDE.md` assente/presente, `--force` non tocca file utente
- [ ] Matrice CI: Windows, macOS, Linux × Python 3.10–3.13

## Rischi e punti aperti

| Rischio | Mitigazione |
|---|---|
| Formato hook di Claude Code cambia | Hook isolati in pochi file versionati; test di contratto stdin/exit code |
| Windows: espansione di `$CLAUDE_PROJECT_DIR` nel comando hook | **Da verificare su Windows reale** prima del rilascio; fallback: gli script risolvono la root da soli (`CLAUDE_PROJECT_DIR` o cwd) e si può usare un path relativo |
| L'agente scrive file via shell aggirando `guard_edit` | `verify_gate` controlla comunque tutti i file cambiati rispetto a `HEAD` |
| Progetti senza test → verifica debole | Il template del piano chiede un test che fallisce prima della fix |
| Utente frustrato da blocchi troppo rigidi | Tutto configurabile in `guardrails.json`; limiti di default generosi |

## Criteri di accettazione (Definition of Done)

- [ ] `pip install vibeissue && vibeissue guardrails init` in un repo vuoto produce un setup funzionante senza altre azioni
- [ ] In Claude Code: una modifica senza piano viene bloccata con un messaggio comprensibile
- [ ] In Claude Code: `/next N` porta un'issue reale fino al branch con test verdi
- [ ] Un repo con hook utente già presenti in `.claude/settings.json` li mantiene dopo `init`
- [ ] Nessuna nuova dipendenza runtime
- [ ] Docs EN/IT pubblicate su vibeissue.github.io/docs
