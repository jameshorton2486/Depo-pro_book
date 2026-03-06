"""Common helpers for agent modules."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from app.config import settings


def read_prompt(filename: str) -> str:
    path = settings.prompts_dir / filename
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8")


def read_governance(filename: str) -> str:
    path = settings.governance_dir / filename
    if not path.exists():
        raise FileNotFoundError(f"Governance file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_log(name: str, content: str) -> Path:
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = settings.logs_dir / f"{stamp}_{name}.log"
    path.write_text(content.strip() + "\n", encoding="utf-8")
    return path
