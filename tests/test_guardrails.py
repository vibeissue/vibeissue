"""Tests for vibeissue guardrails: hooks (via subprocess + JSON stdin) and the init/check CLI."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from vibeissue import guardrails  # noqa: E402
from vibeissue.github_issue import format_issue  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git required")

PLAN_OK = """# Plan
## Goal
Fix the add function.
## Files
- app.py
- tests/test_app.py
## Acceptance criteria
- [x] test green
"""


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    root = tmp_path / "proj"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.email", "t@example.com")
    git(root, "config", "user.name", "t")
    (root / "app.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "init")
    assert guardrails.init(root, python=sys.executable) == 0
    git(root, "add", "-A")
    git(root, "commit", "-qm", "guardrails")
    return root


def hook(root: Path, name: str, payload: dict | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(root))
    env.pop("VIBEISSUE_GUARDRAILS_CHECK", None)
    return subprocess.run(
        [sys.executable, "-B", str(root / ".claude" / "hooks" / name)],
        cwd=root, env=env, input=json.dumps(payload or {}),
        capture_output=True, text=True, encoding="utf-8",
    )


def write_plan(root: Path, text: str) -> None:
    (root / ".vibeissue" / "PLAN.md").write_text(text, encoding="utf-8")


def edit(root: Path, path: str) -> subprocess.CompletedProcess:
    return hook(root, "guard_edit.py", {"tool_input": {"file_path": str(root / path)}})


# --- init -------------------------------------------------------------------

def test_init_installs_files_and_settings(project: Path) -> None:
    dot = project / ".claude"
    for rel in guardrails.NEUTRAL_FILES + list(guardrails.I18N_FILES.values()) + ["guardrails.json"]:
        assert (dot / rel).is_file(), rel
    assert (project / "LESSONS.md").is_file()
    assert guardrails.CLAUDE_IMPORT in (project / "CLAUDE.md").read_text(encoding="utf-8")
    settings = (dot / "settings.json").read_text(encoding="utf-8")
    assert "{{PYTHON}}" not in settings
    pre = json.loads(settings)["hooks"]["PreToolUse"]
    assert len(pre) == 2
    assert any(g["matcher"] == "Bash|PowerShell" for g in pre)  # Windows agents use the PowerShell tool
    assert (project / ".vibeissue" / ".gitignore").read_text(encoding="utf-8").strip().endswith("*")
    assert not list((project / ".claude").rglob("PLAN.md"))  # plan lives outside .claude/ (sensitive dir)


def test_init_updates_old_bash_matcher(tmp_path: Path) -> None:
    dot = tmp_path / ".claude"
    dot.mkdir()
    old = {"matcher": "Bash", "hooks": [{"type": "command", "command": 'python -B "$CLAUDE_PROJECT_DIR/.claude/hooks/guard_bash.py"'}]}
    (dot / "settings.json").write_text(json.dumps({"hooks": {"PreToolUse": [old]}}))
    assert guardrails.init(tmp_path) == 0
    pre = json.loads((dot / "settings.json").read_text())["hooks"]["PreToolUse"]
    bash = [g for g in pre if any("guard_bash" in h["command"] for h in g["hooks"])]
    assert len(bash) == 1 and bash[0]["matcher"] == "Bash|PowerShell"


def test_init_is_idempotent(project: Path) -> None:
    before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file() and ".git" not in p.parts}
    assert guardrails.init(project, python=sys.executable) == 0
    after = {p: p.read_bytes() for p in project.rglob("*") if p.is_file() and ".git" not in p.parts}
    assert before == after


def test_init_keeps_user_hooks_and_files(tmp_path: Path) -> None:
    dot = tmp_path / ".claude"
    dot.mkdir()
    user_hook = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}
    (dot / "settings.json").write_text(json.dumps({"hooks": {"PreToolUse": [user_hook]}, "model": "x"}))
    (tmp_path / "CLAUDE.md").write_text("# My rules\n", encoding="utf-8")
    (tmp_path / "LESSONS.md").write_text("mine\n", encoding="utf-8")
    assert guardrails.init(tmp_path, python="py -3", lang="it") == 0
    assert guardrails.init(tmp_path, python="py -3", lang="it", force=True) == 0
    s = json.loads((dot / "settings.json").read_text(encoding="utf-8"))
    assert s["model"] == "x"
    cmds = [h["command"] for g in s["hooks"]["PreToolUse"] for h in g["hooks"]]
    assert "echo mine" in cmds
    assert sum("guard_bash.py" in c for c in cmds) == 1
    assert all(c.startswith("py -3 -B") for c in cmds if "guard_" in c)
    assert (tmp_path / "LESSONS.md").read_text(encoding="utf-8") == "mine\n"
    claude = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert claude.startswith("# My rules\n") and claude.count(guardrails.CLAUDE_IMPORT) == 1
    assert "Obiettivo" in (dot / "task" / "PLAN.template.md").read_text(encoding="utf-8")


def test_init_empty_settings_file(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "settings.json").write_text("")
    assert guardrails.init(tmp_path) == 0
    assert "Stop" in json.loads((tmp_path / ".claude" / "settings.json").read_text())["hooks"]


def test_init_python_change_updates_in_place(project: Path) -> None:
    assert guardrails.init(project, python="python9") == 0
    s = json.loads((project / ".claude" / "settings.json").read_text(encoding="utf-8"))
    cmds = [h["command"] for groups in s["hooks"].values() for g in groups for h in g["hooks"]]
    assert len(cmds) == 4 and all(c.startswith("python9 -B") for c in cmds)


# --- guard_edit ---------------------------------------------------------------

def test_edit_blocked_without_plan(project: Path) -> None:
    r = edit(project, "app.py")
    assert r.returncode == 2 and "PLAN.md" in r.stderr


def test_edit_blocked_with_todo_goal(project: Path) -> None:
    write_plan(project, "## Goal\nTODO\n## Files\n- app.py\n")
    assert edit(project, "app.py").returncode == 2


def test_edit_blocked_with_empty_files(project: Path) -> None:
    write_plan(project, "## Goal\nDo it\n## Files\n\n## Acceptance criteria\n- [ ] x\n")
    assert edit(project, "app.py").returncode == 2


def test_edit_allowed_in_plan_blocked_outside(project: Path) -> None:
    write_plan(project, PLAN_OK)
    assert edit(project, "app.py").returncode == 0
    r = edit(project, "other.py")
    assert r.returncode == 2 and "other.py" in r.stderr


def test_edit_italian_plan_and_glob(project: Path) -> None:
    write_plan(project, "## Obiettivo\nSistema\n## File\n- src/**\n## Criteri di accettazione\n- [ ] ok\n")
    assert edit(project, "src/pkg/mod.py").returncode == 0
    assert edit(project, "app.py").returncode == 2


def test_edit_protected_and_always_allowed(project: Path) -> None:
    write_plan(project, PLAN_OK)
    assert edit(project, ".claude/guardrails.json").returncode == 2
    assert edit(project, ".claude/hooks/common.py").returncode == 2
    assert edit(project, ".env").returncode == 2
    assert edit(project, "LESSONS.md").returncode == 0
    (project / ".vibeissue" / "PLAN.md").unlink()
    assert edit(project, ".vibeissue/PLAN.md").returncode == 0


# --- guard_bash ---------------------------------------------------------------

@pytest.mark.parametrize("cmd", ["git push --force origin main", "GIT RESET --HARD", "rm -rf build", "pip install x"])
def test_bash_blocked(project: Path, cmd: str) -> None:
    assert hook(project, "guard_bash.py", {"tool_input": {"command": cmd}}).returncode == 2


@pytest.mark.parametrize("cmd", ["git status", "python -m pytest -q", "ls"])
def test_bash_allowed(project: Path, cmd: str) -> None:
    assert hook(project, "guard_bash.py", {"tool_input": {"command": cmd}}).returncode == 0


# --- verify_gate --------------------------------------------------------------

def test_gate_passes_without_changes(project: Path) -> None:
    assert hook(project, "verify_gate.py").returncode == 0


def test_gate_blocks_change_without_plan(project: Path) -> None:
    (project / "app.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    r = hook(project, "verify_gate.py")
    assert r.returncode == 2 and "PLAN.md" in r.stderr


def test_gate_blocks_syntax_error(project: Path) -> None:
    write_plan(project, PLAN_OK)
    (project / "app.py").write_text("def add(a, b)\n    return a + b\n", encoding="utf-8")
    r = hook(project, "verify_gate.py")
    assert r.returncode == 2 and "SyntaxError" in r.stderr


def test_gate_blocks_unchecked_criteria_and_extra_files(project: Path) -> None:
    write_plan(project, PLAN_OK.replace("[x]", "[ ]"))
    (project / "app.py").write_text("def add(a, b):\n    return b + a\n", encoding="utf-8")
    (project / "extra.txt").write_text("x\n", encoding="utf-8")
    r = hook(project, "verify_gate.py")
    assert r.returncode == 2
    assert "extra.txt" in r.stderr and "[x]" in r.stderr


def test_gate_ignores_pycache_and_passes(project: Path) -> None:
    write_plan(project, PLAN_OK)
    (project / "app.py").write_text("def add(a, b):\n    return b + a\n", encoding="utf-8")
    (project / "__pycache__").mkdir()
    (project / "__pycache__" / "app.cpython-313.pyc").write_bytes(b"\0")
    r = hook(project, "verify_gate.py")
    assert r.returncode == 0, r.stderr


def test_gate_diff_limit(project: Path) -> None:
    write_plan(project, PLAN_OK)
    (project / "app.py").write_text("x = 1\n" * 500, encoding="utf-8")
    r = hook(project, "verify_gate.py")
    assert r.returncode == 2 and "Diff" in r.stderr


def test_gate_attempts_then_release(project: Path) -> None:
    (project / "app.py").write_text("broken(\n", encoding="utf-8")
    codes = [hook(project, "verify_gate.py").returncode for _ in range(5)]
    assert codes == [2, 2, 2, 2, 0]
    assert not (project / ".vibeissue" / ".attempts").exists()


# --- detect / check / status ---------------------------------------------------

def test_detect_python_and_env_named_paths(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "environment_utils.py").write_text("X = 1\n", encoding="utf-8")
    assert guardrails.detect(project) == 0
    assert "pysyntax.py" in capsys.readouterr().out


def test_detected_commands_run_via_shell(project: Path) -> None:
    sys.path.insert(0, str(project / ".claude" / "hooks"))
    try:
        import detect as hook_detect
        cmds, _ = hook_detect.detect(str(project))
    finally:
        sys.path.pop(0)
    assert cmds
    for c in cmds:
        assert subprocess.run(c, shell=True, cwd=project, capture_output=True).returncode == 0, c


def test_check_ok_and_failure(project: Path) -> None:
    assert guardrails.check(project) == 0
    (project / "app.py").write_text("broken(\n", encoding="utf-8")
    git(project, "commit", "-qam", "broken")  # committed: still caught by check mode
    assert guardrails.check(project) == 1
    assert not (project / ".vibeissue" / ".attempts").exists()


def test_check_requires_init(tmp_path: Path) -> None:
    assert guardrails.check(tmp_path) == 1


def test_status(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert guardrails.status(project) == 0
    out = capsys.readouterr().out
    assert "4/4" in out and "aggiornati" in out
    hook_file = project / ".claude" / "hooks" / "guard_bash.py"
    hook_file.write_text(hook_file.read_text(encoding="utf-8").replace("0.2.0", "0.1.9"), encoding="utf-8")
    guardrails.status(project)
    assert "Obsoleti: hooks/guard_bash.py (0.1.9)" in capsys.readouterr().out


def test_status_not_installed(tmp_path: Path) -> None:
    assert guardrails.status(tmp_path) == 1


# --- show ---------------------------------------------------------------------

def test_format_issue() -> None:
    issue = {"number": 7, "state": "open", "title": "Bug", "labels": [{"name": "bug"}],
             "user": {"login": "ann"}, "html_url": "u", "body": "Body text"}
    out = format_issue(issue, [{"user": {"login": "bob"}, "created_at": "t", "body": "LGTM"}])
    assert out.startswith("#7 [open] Bug")
    assert "labels: bug" in out and "Body text" in out and "comment by bob" in out and "LGTM" in out


def test_show_cli_json(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    from vibeissue import github_issue as gi

    calls = []

    def fake(method, path, **kw):
        calls.append(path)
        if path.endswith("/comments?per_page=100"):
            return [{"user": {"login": "bob"}, "created_at": "t", "body": "hi"}]
        return {"number": 3, "state": "open", "title": "T", "labels": [], "user": {"login": "a"},
                "html_url": "u", "body": "b", "comments": 1}

    monkeypatch.setattr(gi, "api_request", fake)
    monkeypatch.setattr(gi, "get_token", lambda: "x")
    monkeypatch.setattr(gi, "after_success", lambda c: None)
    monkeypatch.setenv("GITHUB_REPO", "o/r")
    monkeypatch.setattr(sys, "argv", ["vibeissue", "show", "3", "--json"])
    assert gi.main() == 0
    data = json.loads(capsys.readouterr().out)
    assert data["number"] == 3 and data["comments"][0]["body"] == "hi"
    assert calls[0] == "/repos/o/r/issues/3"


def test_show_rejects_pull_request(monkeypatch: pytest.MonkeyPatch) -> None:
    from vibeissue import github_issue as gi

    monkeypatch.setattr(gi, "api_request", lambda *a, **k: {"number": 1, "pull_request": {}})
    monkeypatch.setattr(gi, "get_token", lambda: "x")
    monkeypatch.setenv("GITHUB_REPO", "o/r")
    monkeypatch.setattr(sys, "argv", ["vibeissue", "show", "1"])
    with pytest.raises(SystemExit) as e:
        gi.main()
    assert e.value.code == 1


def test_guardrails_dispatch_from_main(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from vibeissue import github_issue as gi

    monkeypatch.setattr(sys, "argv", ["vibeissue", "guardrails", "status", "--target", str(tmp_path)])
    assert gi.main() == 1  # not installed, but dispatched without needing a token
