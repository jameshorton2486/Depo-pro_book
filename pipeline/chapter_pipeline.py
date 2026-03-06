"""End-to-end chapter pipeline orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from agents.consistency_agent import ConsistencyAgent
from agents.draft_agent import DraftAgent
from agents.legal_accuracy_agent import LegalAccuracyAgent
from agents.refine_agent import RefineAgent
from agents.verify_agent import VerifyAgent
from app.config import settings
from app.structured_logging import log_event
from memory.vector_store import ManuscriptVectorStore


@dataclass(slots=True)
class PipelineResult:
    chapter_id: str
    drafted_text: str
    verification_report: str
    refined_output: str
    consistency_report: str
    legal_accuracy_report: str


def _chapter_path(chapter_id: str) -> Path:
    return settings.book_dir / f"{chapter_id.zfill(2)}.md"


def _read_chapter(chapter_id: str) -> str:
    path = _chapter_path(chapter_id)
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def _write_chapter(chapter_id: str, text: str) -> Path:
    path = _chapter_path(chapter_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")
    return path


def _extract_refined_text(refined_output: str) -> str:
    marker = "## REFINED_CHAPTER"
    if marker in refined_output:
        return refined_output.split(marker, maxsplit=1)[1].strip()
    return refined_output.strip()


class ChapterPipeline:
    def __init__(self) -> None:
        self.vector_store = ManuscriptVectorStore()
        self.draft_agent = DraftAgent()
        self.verify_agent = VerifyAgent()
        self.refine_agent = RefineAgent()
        self.consistency_agent = ConsistencyAgent()
        self.legal_accuracy_agent = LegalAccuracyAgent()

    def run(self, chapter_id: str) -> PipelineResult:
        log_event("pipeline", "started", chapter_id=chapter_id)
        chapter_seed = _read_chapter(chapter_id)
        log_event("load_chapter_seed", "completed", chapter_id=chapter_id, details={"chars": len(chapter_seed)})

        all_chapters = {
            file.stem: file.read_text(encoding="utf-8")
            for file in sorted(settings.book_dir.glob("*.md"))
        }
        log_event("load_all_chapters", "completed", chapter_id=chapter_id, details={"chapter_count": len(all_chapters)})
        self.vector_store.embed_all_chapters_on_first_load(all_chapters)
        log_event("vector_embed_first_load", "completed", chapter_id=chapter_id)

        retrieved = self.vector_store.retrieve_relevant_sections(chapter_seed or f"Chapter {chapter_id}")
        log_event("vector_retrieve_context", "completed", chapter_id=chapter_id, details={"hits": len(retrieved)})
        context = "\n\n".join([f"Chapter {c.chapter_id} (distance={c.score:.4f}):\n{c.text[:1200]}" for c in retrieved])

        drafted = self.draft_agent.run(chapter_id=chapter_id, chapter_seed_text=chapter_seed, retrieved_context=context)
        log_event("draft_agent", "completed", chapter_id=chapter_id, details={"chars": len(drafted)})
        verify_report = self.verify_agent.run(chapter_id=chapter_id, chapter_text=drafted, retrieved_context=context)
        log_event("verify_agent", "completed", chapter_id=chapter_id, details={"chars": len(verify_report)})
        refined_output = self.refine_agent.run(chapter_id=chapter_id, chapter_text=drafted, verification_report=verify_report)
        log_event("refine_agent", "completed", chapter_id=chapter_id, details={"chars": len(refined_output)})

        final_text = _extract_refined_text(refined_output)
        chapter_file = _write_chapter(chapter_id, final_text)
        log_event("write_chapter", "completed", chapter_id=chapter_id, details={"path": str(chapter_file), "chars": len(final_text)})
        self.vector_store.update_chapter(chapter_id, final_text)
        log_event("vector_update_chapter", "completed", chapter_id=chapter_id)

        updated_chapters = {
            file.stem: file.read_text(encoding="utf-8")
            for file in sorted(settings.book_dir.glob("*.md"))
        }
        consistency = self.consistency_agent.run(updated_chapters)
        log_event("consistency_agent", "completed", chapter_id=chapter_id, details={"chars": len(consistency)})
        legal = self.legal_accuracy_agent.run(chapter_id, final_text)
        log_event("legal_accuracy_agent", "completed", chapter_id=chapter_id, details={"chars": len(legal)})
        log_event("pipeline", "completed", chapter_id=chapter_id)

        return PipelineResult(
            chapter_id=chapter_id,
            drafted_text=drafted,
            verification_report=verify_report,
            refined_output=refined_output,
            consistency_report=consistency,
            legal_accuracy_report=legal,
        )
