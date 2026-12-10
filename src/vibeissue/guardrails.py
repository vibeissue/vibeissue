# Copyright (c) 2024-2026 Antonio Trento — https://antoniotrento.net
"""vibeissue guardrails — install and run Claude Code guardrail hooks.

    vibeissue guardrails init   [--target DIR] [--python CMD] [--lang en|it] [--force]
    vibeissue guardrails detect [--target DIR]
    vibeissue guardrails check  [--target DIR]
    vibeissue guardrails status [--target DIR]

Stdlib only. The hook scripts themselves live in skeleton/.claude/hooks and are
reused here (detect, check) instead of duplicating their logic.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from vibeissue import __version__

SKELETON = Path(__file__).resolve().parent / "skeleton" / ".claude"
LANGS = ("en", "it")
CLAUDE_IMPORT = "@.claude/GUARDRAILS.md"
HEADER_RE = re.compile(r"vibeissue-guardrails:\s*([0-9][\w.\-]*)")
PLACEHOLDER = "{{PYTHON}}"

# Copied as-is; refreshed only with --force.
NEUTRAL_FILES = [
    "hooks/common.py",
    "hooks/detect.py",
    "hooks/pysyntax.py",
    "hooks/guard_edit.py",
    "hooks/guard_bash.py",
    "hooks/verify_gate.py",
]
# Language-specific source (under i18n/<lang>/) → destination under .claude/; refreshed with --force.
I18N_FILES = {
    "GUARDRAILS.md": "GUARDRAILS.md",
    "commands/next.md": "commands/next.md",
    "task/PLAN.template.md": "task/PLAN.template.md",
}
# Files that carry a version header and are compared by `status`.
VERSIONED = NEUTRAL_FILES + list(I18N_FILES.values())
# Working dir for the active plan and attempt counter (outside .claude/, which Claude Code
# treats as sensitive and would prompt for on every write).
WORK_DIR = ".vibeissue"
HOOK_SCRIPTS = ("guard_edit.py", "guard_bash.py", "verify_gate.py", "detect.py")


def default_python() -> str:
    return "python" if os.name == "nt" else "python3"


def hook_python(python: str) -> str:
    """Interpreter as written in the hook command.

    A path to an existing file (e.g. C:\\venv\\Scripts\\python.exe) gets forward slashes and quotes,
    because Claude Code runs hook commands through a shell (bash, also on Windows).
    Anything else (`python3`, `py -3`) is kept as typed.
    """
    if os.path.isfile(python):
        return '"' + python.replace("\\", "/") + '"'
    return python


def _say(action: str, path: Path, target: Path) -> None:
    try:
        shown = path.relative_to(target).as_posix()
    except ValueError:
        shown = str(path)
    print(f"  {action}: {shown}")


def _copy(src: Path, dst: Path, target: Path, *, force: bool) -> None:
    if dst.exists() and not force:
        _say("SALTATO (esiste)", dst, target)
        return
    existed = dst.exists()
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    _say("AGGIORNATO" if existed else "COPIATO", dst, target)


def _is_ours(command: str) -> bool:
    return any(f".claude/hooks/{name}" in command.replace("\\", "/") for name in HOOK_SCRIPTS)


def merge_settings(existing: dict[str, Any], ours: dict[str, Any]) -> dict[str, Any]:
    """Add vibeissue hooks to existing Claude Code settings without removing or duplicating anything.

    A hook group that already runs one of our scripts is updated in place (e.g. new --python);
    every other hook of the user is kept as is.
    """
    merged = json.loads(json.dumps(existing))  # deep copy
    hooks = merged.setdefault("hooks", {})
    for event, groups in ours.get("hooks", {}).items():
        current = hooks.setdefault(event, [])
        for group in groups:
            cmd = group["hooks"][0]["command"]
            script = cmd.replace("\\", "/").split(".claude/hooks/")[-1].split('"')[0]
            replaced = False
            for cur in current:
                for h in cur.get("hooks", []):
                    c = h.get("command", "").replace("\\", "/")
                    if _is_ours(c) and c.split(".claude/hooks/")[-1].split('"')[0] == script:
                        h.update(group["hooks"][0])
                        if "matcher" in group:
                            cur["matcher"] = group["matcher"]
                        replaced = True
            if not replaced:
                current.append(json.loads(json.dumps(group)))
    deny_ours = ours.get("permissions", {}).get("deny", [])
    if deny_ours:
        perms = merged.setdefault("permissions", {})
        deny = perms.setdefault("deny", [])
        for rule in deny_ours:
            if rule not in deny:
                deny.append(rule)
    return merged


def _load_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"{path} non contiene un oggetto JSON")
    return data


def init(target: Path, *, python: str | None = None, lang: str = "en", force: bool = False) -> int:
    target = target.resolve()
    if not target.is_dir():
        print(f"ERRORE: directory target non trovata: {target}", file=sys.stderr)
        return 1
    if lang not in LANGS:
        print(f"ERRORE: --lang deve essere uno tra {', '.join(LANGS)}", file=sys.stderr)
        return 1
    python = python or default_python()
    dot = target / ".claude"
    print(f"Guardrails vibeissue {__version__} in: {target}  (lang={lang}, python={python})")

    for rel in NEUTRAL_FILES:
        _copy(SKELETON / rel, dot / rel, target, force=force)
    for src_rel, dst_rel in I18N_FILES.items():
        _copy(SKELETON / "i18n" / lang / src_rel, dot / dst_rel, target, force=force)

    # User-owned files: created once, never overwritten (not even with --force).
    _copy(SKELETON / "guardrails.json", dot / "guardrails.json", target, force=False)
    _copy(SKELETON / "i18n" / lang / "LESSONS.md", target / "LESSONS.md", target, force=False)

    work = target / WORK_DIR
    work.mkdir(exist_ok=True)
    gi = work / ".gitignore"
    if gi.is_file():
        _say("SALTATO (esiste)", gi, target)
    else:
        gi.write_text("# vibeissue guardrails: piano attivo e contatore tentativi, mai committati\n*\n", encoding="utf-8")
        _say("CREATO", gi, target)

    claude_md = target / "CLAUDE.md"
    text = claude_md.read_text(encoding="utf-8") if claude_md.is_file() else ""
    if CLAUDE_IMPORT in text:
        _say("SALTATO (import presente)", claude_md, target)
    else:
        sep = "" if not text or text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
        claude_md.write_text(f"{text}{sep}## Guardrails\n\n{CLAUDE_IMPORT}\n", encoding="utf-8")
        _say("AGGIORNATO" if text else "CREATO", claude_md, target)

    settings_path = dot / "settings.json"
    ours = json.loads(
        (SKELETON / "settings.json").read_text(encoding="utf-8")
        .replace(PLACEHOLDER, json.dumps(hook_python(python))[1:-1])
    )
    try:
        existing = _load_json(settings_path)
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"ERRORE: {settings_path} non e' JSON valido ({exc}). Correggilo e riprova.", file=sys.stderr)
        return 1
    merged = merge_settings(existing, ours)
    if merged != existing:
        settings_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        _say("AGGIORNATO" if existing else "CREATO", settings_path, target)
    else:
        _say("SALTATO (hook gia' registrati)", settings_path, target)

    print()
    print("Fatto. Prossimi passi:")
    print("  1. Committa .claude/, LESSONS.md e CLAUDE.md (.vibeissue/ resta fuori da git)")
    print("  2. Controlla i comandi di verifica: vibeissue guardrails detect")
    print("  3. Riavvia Claude Code nel progetto e lancia: /next <numero issue>")
    return 0


def _hooks_dir(target: Path) -> Path:
    installed = target / ".claude" / "hooks"
    return installed if (installed / "detect.py").is_file() else SKELETON / "hooks"


def detect(target: Path) -> int:
    target = target.resolve()
    sys.path.insert(0, str(_hooks_dir(target)))
    try:
        import detect as hook_detect  # type: ignore[import-not-found]
    finally:
        sys.path.pop(0)
    cmds, notes = hook_detect.detect(str(target))
    print("Comandi di verifica rilevati:" if cmds else "Nessun comando di verifica rilevato.")
    for c in cmds:
        print(f"  {c}")
    for n in notes:
        print(f"Nota: {n}")
    return 0


def check(target: Path) -> int:
    """Run the Stop-gate logic outside Claude Code. Exit 0 = ok, 1 = problems."""
    target = target.resolve()
    gate = target / ".claude" / "hooks" / "verify_gate.py"
    if not gate.is_file() or not (target / ".claude" / "guardrails.json").is_file():
        print("ERRORE: guardrails non installati. Esegui prima: vibeissue guardrails init", file=sys.stderr)
        return 1
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(target), VIBEISSUE_GUARDRAILS_CHECK="1")
    r = subprocess.run(
        [sys.executable, "-B", str(gate)],
        cwd=target, env=env, input="{}", text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode == 0:
        print("Guardrails check: OK")
        return 0
    return 1


def _version_of(path: Path) -> str | None:
    try:
        head = path.read_text(encoding="utf-8", errors="ignore")[:400]
    except OSError:
        return None
    m = HEADER_RE.search(head)
    return m.group(1) if m else None


def status(target: Path) -> int:
    target = target.resolve()
    dot = target / ".claude"
    print(f"Progetto: {target}")
    print(f"Pacchetto vibeissue: {__version__}")
    settings = {}
    try:
        settings = _load_json(dot / "settings.json")
    except (ValueError, json.JSONDecodeError):
        print("ATTENZIONE: .claude/settings.json non e' JSON valido")
    registered = {
        s for s in HOOK_SCRIPTS
        for groups in settings.get("hooks", {}).values() for g in groups for h in g.get("hooks", [])
        if f".claude/hooks/{s}" in h.get("command", "").replace("\\", "/")
    }
    installed = (dot / "hooks" / "verify_gate.py").is_file()
    print(f"Installati: {'si' if installed else 'no'}")
    print(f"Hook registrati in settings.json: {len(registered)}/{len(HOOK_SCRIPTS)}")
    if not installed:
        print("→ vibeissue guardrails init")
        return 1

    outdated, missing = [], []
    for rel in VERSIONED:
        p = dot / rel
        if not p.is_file():
            missing.append(rel)
            continue
        v = _version_of(p)
        if v != __version__:
            outdated.append(f"{rel} ({v or 'senza versione'})")
    for label, items in (("Mancanti", missing), ("Obsoleti", outdated)):
        if items:
            print(f"{label}: " + ", ".join(items))
    if missing or outdated or len(registered) < len(HOOK_SCRIPTS):
        print("→ vibeissue guardrails init --force   (non tocca guardrails.json, LESSONS.md, CLAUDE.md)")
    else:
        print("File aggiornati alla versione del pacchetto.")

    plan = target / WORK_DIR / "PLAN.md"
    if plan.is_file():
        issue = re.search(r"^##\s+Issue\s*\n+(.+)$", plan.read_text(encoding="utf-8"), re.M)
        print("Piano attivo: .vibeissue/PLAN.md" + (f" — {issue.group(1).strip()}" if issue else ""))
    else:
        print("Piano attivo: nessuno")
    attempts = target / WORK_DIR / ".attempts"
    n = attempts.read_text(encoding="utf-8").strip() if attempts.is_file() else "0"
    print(f"Tentativi di verifica falliti: {n or '0'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vibeissue guardrails",
        description="Guardrail per Claude Code: piano obbligatorio, scope, verifica prima dello stop.",
    )
    sub = parser.add_subparsers(dest="action", required=True)

    def add(name: str, help_: str) -> argparse.ArgumentParser:
        p = sub.add_parser(name, help=help_)
        p.add_argument("--target", default=".", help="Root del progetto (default: directory corrente)")
        return p

    p_init = add("init", "Installa o aggiorna i guardrail nel progetto")
    p_init.add_argument("--python", help=f"Interprete per gli hook (default: {default_python()})")
    p_init.add_argument("--lang", choices=LANGS, default="en", help="Lingua dei testi per l'agente")
    p_init.add_argument("--force", action="store_true",
                        help="Aggiorna hook e template (mai guardrails.json, LESSONS.md, CLAUDE.md)")
    add("detect", "Mostra i comandi di verifica rilevati")
    add("check", "Esegue la verifica fuori da Claude Code (exit 0/1, utile come pre-push)")
    add("status", "Stato installazione, versioni, piano attivo")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    target = Path(args.target)
    if args.action == "init":
        return init(target, python=args.python, lang=args.lang, force=args.force)
    if args.action == "detect":
        return detect(target)
    if args.action == "check":
        return check(target)
    return status(target)


if __name__ == "__main__":
    raise SystemExit(main())
