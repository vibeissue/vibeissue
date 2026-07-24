# Copyright (c) 2024-2026 Antonio Trento — https://antoniotrento.net
"""Resolve the project root that owns tracker/, .env, and agent rules."""

from __future__ import annotations

import os
from pathlib import Path

_MARKERS = (
    Path("tracker") / "github_repo",
    Path("AGENTS.md"),
    Path(".cursor") / "rules" / "github-issues.mdc",
    Path("tracker") / "labels.yml",
)


def project_root() -> Path:
    """Prefer VIBEISSUE_ROOT, then walk cwd upward for skeleton markers, else cwd."""
    override = os.environ.get("VIBEISSUE_ROOT", "").strip()
    if override:
        return Path(override).expanduser().resolve()

    start = Path.cwd().resolve()
    for candidate in (start, *start.parents):
        if any((candidate / marker).is_file() for marker in _MARKERS):
            return candidate
    return start
