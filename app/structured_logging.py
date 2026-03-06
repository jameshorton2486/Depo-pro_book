"""Structured JSON logging helpers for pipeline and CLI events."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from app.config import settings


EVENT_LOG_NAME = "pipeline_events.jsonl"


def log_event(step: str, status: str, chapter_id: str | None = None, details: Mapping[str, Any] | None = None) -> Path:
    """Append one structured event record to logs/pipeline_events.jsonl."""
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "status": status,
    }
    if chapter_id is not None:
        payload["chapter_id"] = chapter_id
    if details:
        payload["details"] = dict(details)

    log_path = settings.logs_dir / EVENT_LOG_NAME
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=True) + "\n")
    return log_path
