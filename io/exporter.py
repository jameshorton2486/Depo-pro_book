"""Export chapters to markdown or PDF formats."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from app.config import settings

CALLOUT_GUIDE = """
Supported callouts for layout systems:

> [!PRO TIP]
> Keep your realtime dictionary synchronized across CAT and ASR tools.

> [!JURISDICTION WATCH]
> Verify local deposition notice timing before scheduling.

> [!COMMON PITFALL]
> Do not infer inaudible terms without an explicit notation.
""".strip()


def export_markdown(chapter_id: str) -> Path:
    source = settings.book_dir / f"{chapter_id.zfill(2)}.md"
    if not source.exists():
        raise FileNotFoundError(f"Chapter not found: {source}")
    content = source.read_text(encoding="utf-8")
    output = settings.exports_markdown_dir / f"chapter_{chapter_id.zfill(2)}.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content.strip() + "\n\n" + CALLOUT_GUIDE + "\n", encoding="utf-8")
    return output


def export_pdf(chapter_id: str) -> Path:
    pandoc_path = shutil.which("pandoc")
    if not pandoc_path:
        raise RuntimeError("Pandoc is not installed or not found in PATH")

    source = settings.book_dir / f"{chapter_id.zfill(2)}.md"
    if not source.exists():
        raise FileNotFoundError(f"Chapter not found: {source}")

    destination = settings.exports_pdf_dir / f"chapter_{chapter_id.zfill(2)}.pdf"
    destination.parent.mkdir(parents=True, exist_ok=True)

    command = [
        pandoc_path,
        str(source),
        "-o",
        str(destination),
        "--from",
        "gfm",
        "--pdf-engine=xelatex",
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"Pandoc failed: {result.stderr.strip()}")

    return destination
