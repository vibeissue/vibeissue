# Guardrail (Claude Code)

vibeissue porta il lavoro **all'**agente tramite le GitHub Issues. I guardrail controllano **come** l'agente lo esegue: lo tengono nello scope e gli impediscono di dichiarare "fatto" con i test rossi.

Sono **imposti dagli hook di Claude Code**, non solo scritti come istruzioni. Se l'agente viola una regola, l'azione viene bloccata e gli viene spiegato perché.

```
issue GitHub → piano → modifiche nello scope → verifica automatica → lezione → PR che chiude l'issue
```

## Installazione

```bash
pip install -U vibeissue
vibeissue guardrails init            # nella root del progetto
# oppure, adottando un nuovo progetto:
vibeissue-adopt --target ../mio-repo --repo myorg/my-app --guardrails
```

Fai il commit dei file generati, apri il progetto in Claude Code e scrivi:

```
/next 42
```

## Cosa viene bloccato

| Quando | Bloccato se |
|---|---|
| Ogni modifica a un file | manca `.claude/task/PLAN.md` · obiettivo vuoto · file non elencato nel piano · file protetto (hook, config, `.env`) |
| Ogni comando shell | `push --force`, `reset --hard`, `rm -rf`, `--no-verify`, installazione di dipendenze, scrittura di file via shell, … |
| L'agente dice di aver finito | verifica fallita · criteri di accettazione non spuntati · file cambiati fuori piano · diff troppo grande |

Dopo `max_verify_attempts` tentativi falliti l'agente può fermarsi, ma deve segnare il task come **Bloccato** nel piano. Non resta in loop a consumare token.

## La verifica è automatica

Non devi sapere quali sono i comandi di test o lint: vibeissue li rileva dai file del progetto.

| Progetto | Comandi |
|---|---|
| Python | controllo sintassi, `pytest` (se ci sono test), `ruff` (se configurato) |
| Node / Vite / React | script `lint`, `typecheck`, `test`, `build` presenti nel `package.json` |
| Jekyll | `jekyll build` |
| Go / Rust / .NET / PHP | comandi standard di build e test |

Per vedere cosa ha trovato:

```bash
vibeissue guardrails detect
```

L'agente vede lo stesso elenco all'inizio di ogni sessione.

Per forzare i tuoi comandi, modifica `.claude/guardrails.json`:

```json
"verify_commands": ["npm run lint", "npm test -- --run"]
```

## Il piano

Ogni task parte da `.claude/task/PLAN.md`:

```markdown
## Obiettivo
Correggere il parsing delle date ISO con timezone.

## File
- src/dates.py
- tests/test_dates.py

## Criteri di accettazione
- [x] Un test riproduce il bug (prima rosso, poi verde)
- [x] Tutti i comandi di verifica passano
- [x] Nessun file toccato fuori da "File"
```

## Lezioni

`LESSONS.md` è la memoria del progetto. L'agente lo legge prima di ogni issue e aggiunge una riga quando corregge un errore che potrebbe ripetere:

```markdown
- [test] Non chiamare l'API reale nei test -> usa il mock in tests/conftest.py (#31)
```

## Configurazione

`.claude/guardrails.json` è l'unico file da modificare.

| Chiave | Default | Significato |
|---|---|---|
| `verify_commands` | `"auto"` | `"auto"` oppure una lista di comandi |
| `max_changed_lines` | `400` | Righe cambiate max rispetto all'ultimo commit |
| `max_changed_files` | `12` | File cambiati max |
| `max_verify_attempts` | `4` | Stop bloccati prima che l'agente possa arrendersi |
| `protected` | hook, settings, `.env*`, `.git` | Mai modificabili |
| `always_allowed` | piano, `LESSONS.md` | Sempre modificabili |
| `ignore_changes` | output di build, log | Esclusi dal conteggio del diff |
| `blocked_bash` | vedi file | Sottostringhe vietate nei comandi shell |

## Altri agenti

Gli hook sono una funzione di Claude Code. Con Cursor, Copilot e gli altri hai comunque lo stesso flusso come **regole scritte** in `AGENTS.md`, e puoi imporre il controllo finale con qualsiasi agente tramite un pre-push hook git:

```bash
vibeissue guardrails check   # exit 1 se la verifica fallisce
```

## Comandi

```bash
vibeissue guardrails init [--python CMD] [--force]
vibeissue guardrails detect
vibeissue guardrails check
vibeissue guardrails status
vibeissue show N
```

## Troubleshooting

| Problema | Soluzione |
|---|---|
| Ogni modifica viene bloccata | L'agente ha saltato il piano: chiedigli `/next N` o di scrivere prima `.claude/task/PLAN.md` |
| `python: command not found` negli hook | `vibeissue guardrails init --python python3 --force` (oppure `py -3` su Windows) |
| La verifica fallisce su qualcosa di non correlato | Sistemalo prima su `main`, oppure imposta `verify_commands` a mano |
| Limiti troppo stretti | Alzali in `.claude/guardrails.json`, oppure dividi l'issue |
| Disattivarli temporaneamente | Rinomina `.claude/settings.json` |
