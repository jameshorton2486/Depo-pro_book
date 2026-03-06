"""Stage 3 editorial refinement agent backed by Gemini."""

from __future__ import annotations

from agents.common import read_prompt, write_log
from agents.provider_clients import GeminiClient
from app.config import settings


class RefineAgent:
    def __init__(self) -> None:
        self.prompt_template = read_prompt("refine_prompt.md")
        self.client = GeminiClient()

    def run(self, chapter_id: str, chapter_text: str, verification_report: str) -> str:
        prompt = self.prompt_template.format(
            chapter_id=chapter_id,
            chapter_text=chapter_text,
            verification_report=verification_report,
        )
        system = (
            "You are a senior legal publishing editor. "
            "Maintain technical precision while improving flow, structure, and voice consistency."
        )
        output = self.client.complete(
            model=settings.models.refine_model,
            system_instruction=system,
            prompt=prompt,
        )
        write_log(f"refine_chapter_{chapter_id}", output)
        return output
