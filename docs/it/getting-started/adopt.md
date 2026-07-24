# Adotta in un progetto

Dopo `pip install vibeissue`:

```bash
vibeissue-adopt --target ../my-repo --repo myorg/my-app
```

In alternativa, dalla cartella del repo clonata:

```bash
python scripts/adopt.py --target ../my-repo --repo myorg/my-app
```

Usa `--force` per sovrascrivere file esistenti. Funziona su **Windows, macOS e Linux**.

## Cosa copia

| Elemento | Scopo |
|----------|-------|
| `scripts/github_issue.py` | CLI (anche usabile senza PyPI) |
| `tracker/*` | Label, esempi, file slug |
| `.github/ISSUE_TEMPLATE/*` | Form web |
| `.github/copilot-instructions.md` | GitHub Copilot |
| `.cursor/rules/github-issues.mdc` | Cursor |
| `AGENTS.md`, `CLAUDE.md` | Regole universali / Claude Code |

## Cosa crea

- `tracker/github_repo` con il tuo slug
- `tracker/import-manifest.json` dall'esempio (se mancante)
- `.secrets/.gitkeep`

## Dopo l'adopt

```bash
cd ../my-repo
vibeissue labels --apply
vibeissue list
```

Apri la cartella nel tuo **agente AI**:

| Piattaforma | File istruzioni |
|-------------|-----------------|
| Cursor | `.cursor/rules/github-issues.mdc` |
| Claude Code | `CLAUDE.md` + `AGENTS.md` |
| Copilot | `.github/copilot-instructions.md` + `AGENTS.md` |
| Altro | Vedi [Piattaforme](../platforms/overview.md) |

Documentazione completa: [vibeissue.github.io/docs/it](https://vibeissue.github.io/docs/it/)
