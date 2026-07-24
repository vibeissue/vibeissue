# Origine

Vibeissue è un **estratto generalizzato** del sistema di tracking usato nel progetto [Qwibo](https://github.com/qwibo/qwibo) (trascrizione audio + riassunto LLM).

## Rimosso dal contesto Qwibo

- Label e template specifici del prodotto (ASR, Electron, Docker)
- Path `data/.secrets/` → sostituito con `.secrets/`
- Variabile `QWIBO_GITHUB_REPO` → `GITHUB_REPO` + `tracker/github_repo`

## Mantenuto

- CLI stdlib senza dipendenza da `gh` — **Windows, macOS, Linux**
- Token da env, `.env`, `.secrets/`, e su Windows lettura opzionale da registry per agenti IDE
- Istruzioni multi-piattaforma (`AGENTS.md` + regole Cursor/Copilot/Claude)
- Import manifest con Legacy ID anti-duplicati
- Regola agente: *esegui lo script, non delegare all'utente*

## Nome

*Vibeissue* = vibe coding + GitHub Issues — un ponte diretto tra la chat dell'agente e il backlog ufficiale.

In precedenza pubblicato come **issuebeam**; rinominato per evitare collisione con un prodotto commerciale non correlato su issuebeam.com.

MIT — Copyright © 2026 [Antonio Trento](https://antoniotrento.net).
