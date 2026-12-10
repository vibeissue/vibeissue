# Lancio: vibeissue 0.2.0 — Guardrails

**Messaggio chiave:** il problema non è far scrivere codice all'agente, è farlo restare nello scope e non dire "fatto" quando non lo è. vibeissue 0.2.0 lo *impone* con gli hook di Claude Code.

**Angolo:** build in public, problema reale vissuto in prima persona. Niente promesse tipo "10x". Mostrare un blocco vero in una GIF.

## Status
- [ ] Release 0.2.0 su PyPI
- [ ] GIF/video: l'agente prova a toccare un file fuori piano → BLOCCATO → si corregge
- [ ] GIF/video: l'agente dice "done" con test rosso → gate lo rimanda indietro
- [ ] Articolo Dev.to/Hashnode
- [ ] Thread X + post LinkedIn
- [ ] Reddit (r/ClaudeAI, r/ChatGPTCoding, r/vibecoding)
- [ ] Show HN (solo dopo avere 1-2 settimane di uso reale e numeri)

## Asset da preparare
1. Repo demo pubblico (piccola app Python o Node) con 3 issue aperte, guardrail installati.
2. Registrazione schermo di `/next 1` completo (2-3 minuti, velocizzato).
3. Due GIF corte (≤10 s) dei blocchi.
4. Numeri onesti da un tuo progetto reale, raccolti in 1-2 settimane: issue chiuse, tentativi bloccati, diff medio. **Non inventarli.**

## X — thread

**1/**
AI coding agents don't fail at writing code.
They fail at *discipline*: touching files nobody asked for, refactoring on a whim, saying "done ✅" with red tests.
vibeissue 0.2.0 adds guardrails that *enforce* the workflow, not just describe it. 🧵

**2/**
How: Claude Code hooks.
- No plan → edits blocked
- File not in the plan → blocked
- Tests/lint/build red → it can't stop
- `push --force`, `rm -rf`, editing its own hooks → blocked
*(GIF: blocked edit)*

**3/**
You don't configure test commands. vibeissue detects them from the project: pytest, ruff, npm scripts, Jekyll, Go, Rust, .NET.

**4/**
`/next 42` → reads the GitHub issue → writes a plan → red test → fix → verify → adds a lesson to LESSONS.md → PR "Closes #42".

**5/**
Zero dependencies, MIT, `pip install vibeissue`.
Works fully with Claude Code; other agents get the same workflow as rules + a pre-push check.
github.com/vibeissue/vibeissue
#buildinpublic #ClaudeCode #vibecoding

## LinkedIn (IT)

Sviluppo molto con agenti AI e il tempo non lo perdo a scrivere codice: lo perdo a rimettere in riga l'agente. File toccati senza motivo, refactoring non richiesti, "fatto!" con i test rossi.

Per questo in vibeissue 0.2.0 ho aggiunto i guardrail per Claude Code. Non sono istruzioni che l'agente può ignorare: sono hook che bloccano l'azione.

→ niente codice senza un piano
→ solo i file previsti dall'issue
→ non può chiudere finché test, lint e build non passano
→ ogni errore corretto diventa una lezione che rilegge la volta dopo

I comandi di verifica li trova da solo in base al progetto. Open source, zero dipendenze: `pip install vibeissue`.

Se usate agenti di coding, quali sono gli errori che vi fanno perdere più tempo?

## Dev.to / Hashnode — scaletta articolo

**Titolo:** *Stop your AI coding agent from going rogue: enforced guardrails with Claude Code hooks*

1. Il problema (esempio reale, con diff)
2. Perché le istruzioni in CLAUDE.md non bastano (l'agente le può ignorare)
3. Hook di Claude Code in 5 righe: PreToolUse, Stop, exit 2
4. Il ciclo: issue → plan → scope → verify → lesson → PR
5. Verifica automatica: come `detect` capisce il progetto
6. Cosa *non* risolve (test deboli, altri agenti) — onestà = credibilità
7. Install + `/next` + link repo demo

## Reddit — r/ClaudeAI

**Titolo:** I made Claude Code unable to say "done" while tests are failing (open source hooks)

Testo breve: problema → 4 bullet dei blocchi → GIF → "feedback welcome, especially on limits that are too strict". Niente tono promozionale, rispondere a tutti i commenti nelle prime 2 ore.

## Show HN (più avanti)

**Titolo:** Show HN: Enforced guardrails for AI coding agents via Claude Code hooks

Pubblicare solo con repo demo + numeri reali. Ricordare che il primo lancio HN è stato shadowbannato: usare un account con attività recente e un dominio non nuovo (github.com va bene come link principale).
