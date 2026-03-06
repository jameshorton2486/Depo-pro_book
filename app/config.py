"""Application settings and model/provider selection."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env", override=True)


@dataclass(slots=True)
class ProviderSettings:
    anthropic_api_key: Optional[str] = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY"))
    openai_api_key: Optional[str] = field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))
    gemini_api_key: Optional[str] = field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))


@dataclass(slots=True)
class ModelSettings:
    draft_provider: str = field(default_factory=lambda: os.getenv("DRAFT_PROVIDER", "anthropic"))
    draft_model: str = field(default_factory=lambda: os.getenv("DRAFT_MODEL", "claude-sonnet-4-6"))
    verify_provider: str = field(default_factory=lambda: os.getenv("VERIFY_PROVIDER", "openai"))
    verify_model: str = field(default_factory=lambda: os.getenv("VERIFY_MODEL", "gpt-4o"))
    refine_provider: str = field(default_factory=lambda: os.getenv("REFINE_PROVIDER", "google"))
    refine_model: str = field(default_factory=lambda: os.getenv("REFINE_MODEL", "gemini-2.0-flash"))
    embedding_model: str = field(default_factory=lambda: os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"))


@dataclass(slots=True)
class AppSettings:
    root_dir: Path = ROOT_DIR
    book_dir: Path = ROOT_DIR / "book" / "chapters"
    prompts_dir: Path = ROOT_DIR / "prompts"
    governance_dir: Path = ROOT_DIR / "governance"
    logs_dir: Path = ROOT_DIR / "logs"
    exports_markdown_dir: Path = ROOT_DIR / "exports" / "markdown"
    exports_pdf_dir: Path = ROOT_DIR / "exports" / "pdf"
    chroma_dir: Path = ROOT_DIR / ".chroma"
    provider: ProviderSettings = field(default_factory=ProviderSettings)
    models: ModelSettings = field(default_factory=ModelSettings)


settings = AppSettings()


def ensure_runtime_dirs() -> None:
    """Create runtime directories if they do not exist."""
    for directory in (
        settings.logs_dir,
        settings.exports_markdown_dir,
        settings.exports_pdf_dir,
        settings.chroma_dir,
        settings.book_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)
