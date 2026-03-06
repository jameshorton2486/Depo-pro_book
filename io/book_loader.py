"""Load and save book chapter markdown files."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

from app.config import settings


def chapter_path(chapter_id: str) -> Path:
    normalized = chapter_id.zfill(2)
    return settings.book_dir / f"{normalized}.md"


def read_chapter(chapter_id: str) -> str:
    path = chapter_path(chapter_id)
    if not path.exists():
        raise FileNotFoundError(f"Chapter not found: {path}")
    return path.read_text(encoding="utf-8")


def write_chapter(chapter_id: str, content: str) -> Path:
    path = chapter_path(chapter_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    return path


def load_all_chapters() -> Dict[str, str]:
    chapters: Dict[str, str] = {}
    for file in sorted(settings.book_dir.glob("*.md")):
        chapters[file.stem] = file.read_text(encoding="utf-8")
    return chapters
