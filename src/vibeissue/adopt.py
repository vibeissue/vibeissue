#!/usr/bin/env python3
"""Copy vibeissue skeleton into another project (Windows-safe, pathlib + shutil)."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

# Relative paths inside the skeleton → same path in target repo
COPY_PATHS = [
    "scripts/github_issue.py",
    "scripts/agent_feedback.py",
    "tracker/labels.yml",
    "tracker/README.md",
    "tracker/import-manifest.example.json",
    "tracker/github_repo.example",
    "tracker/github_token.example",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".github/ISSUE_TEMPLATE/task.yml",
    ".github/copilot-instructions.md",
    ".cursor/rules/github-issues.mdc",
    "AGENTS.md",
    "CLAUDE.md",
]


def skeleton_root() -> Path:
    """Package data skeleton/ if present, else the git repo root (dev layout)."""
    packaged = Path(__file__).resolve().parent / "skeleton"
    if (packaged / "AGENTS.md").is_file():
        return packaged
    # src/vibeissue/adopt.py → repo root is parents[2]
    repo = Path(__file__).resolve().parents[2]
    if (repo / "AGENTS.md").is_file():
        return repo
    print(
        "ERRORE: skeleton vibeissue non trovato (né package data né repo root).",
        file=sys.stderr,
    )
    sys.exit(1)


def validate_repo_slug(slug: str) -> str:
    slug = slug.strip()
    if "/" not in slug or slug.count("/") != 1:
        print(f"ERRORE: --repo deve essere owner/repo, ricevuto: {slug!r}", file=sys.stderr)
        sys.exit(1)
    owner, name = slug.split("/", 1)
    if not owner or not name:
        print(f"ERRORE: --repo non valido: {slug!r}", file=sys.stderr)
        sys.exit(1)
    return slug


def copy_file(src: Path, dst: Path, *, force: bool) -> None:
    if dst.exists() and not force:
        print(f"  SALTATO (esiste): {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    print(f"  COPIATO: {dst}")


def adopt(target: Path, repo: str, *, force: bool = False, guardrails: bool = False, lang: str = "en") -> None:
    target = target.resolve()
    if not target.is_dir():
        print(f"ERRORE: directory target non trovata: {target}", file=sys.stderr)
        sys.exit(1)

    root = skeleton_root()
    print(f"Adozione vibeissue in: {target}")
    print(f"Repository GitHub: {repo}")
    print(f"Skeleton da: {root}")
    print()

    for rel in COPY_PATHS:
        src = root / rel
        if not src.is_file():
            print(f"ERRORE: file sorgente mancante nello skeleton: {src}", file=sys.stderr)
            sys.exit(1)
        dst = target / rel
        copy_file(src, dst, force=force)

    repo_file = target / "tracker" / "github_repo"
    if repo_file.exists() and not force:
        print(f"  SALTATO (esiste): {repo_file}")
    else:
        repo_file.parent.mkdir(parents=True, exist_ok=True)
        repo_file.write_text(repo + "\n", encoding="utf-8")
        print(f"  SCRITTO: {repo_file}")

    manifest = target / "tracker" / "import-manifest.json"
    example = target / "tracker" / "import-manifest.example.json"
    if not manifest.exists() and example.is_file():
        shutil.copy2(example, manifest)
        print(f"  CREATO: {manifest} (da example)")

    secrets_dir = target / ".secrets"
    secrets_dir.mkdir(parents=True, exist_ok=True)
    gitkeep = secrets_dir / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text("", encoding="utf-8")
        print(f"  CREATO: {gitkeep}")

    print()
    print("Fatto. Prossimi passi:")
    print("  1. Configura GITHUB_TOKEN (env, .env o .secrets/github_token)")
    print("  2. vibeissue labels --apply   (oppure: python scripts/github_issue.py labels --apply)")
    print("  3. Apri il progetto nel tuo agente AI (Cursor, Claude Code, Copilot, …)")
    print("     - Docs: https://vibeissue.github.io/docs/platforms/overview/")

    if guardrails:
        from vibeissue.guardrails import init as guardrails_init

        print()
        if guardrails_init(target, lang=lang) != 0:
            sys.exit(1)
        print("  Guardrail: Claude Code ora richiede un piano, resta nello scope e verifica prima di chiudere.")
        print("     - Docs: https://vibeissue.github.io/docs/agent/guardrails/")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Copia lo skeleton vibeissue in un altro repository.",
    )
    parser.add_argument(
        "--target",
        required=True,
        help="Directory del progetto destinazione (es. ../my-repo)",
    )
    parser.add_argument(
        "--repo",
        required=True,
        help="Slug GitHub owner/repo (es. myorg/my-app)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sovrascrive file già presenti",
    )
    parser.add_argument(
        "--guardrails",
        action="store_true",
        help="Installa anche i guardrail per Claude Code (vibeissue guardrails init)",
    )
    parser.add_argument(
        "--lang",
        choices=["en", "it"],
        default="en",
        help="Lingua dei testi guardrail per l'agente (default: en)",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    target = Path(args.target)
    repo = validate_repo_slug(args.repo)
    adopt(target, repo, force=args.force, guardrails=args.guardrails, lang=args.lang)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
