"""Stage 1 drafting agent backed by Anthropic Claude."""

from __future__ import annotations

from agents.common import read_governance, read_prompt, write_log
from agents.provider_clients import AnthropicClient, Message
from app.config import settings


class DraftAgent:
    def __init__(self) -> None:
        self.prompt_template = read_prompt("draft_prompt.md")
        self.style_sheet = read_governance("style_sheet.md")
        self.banned_phrases = read_governance("banned_phrases.md")
        self.client = AnthropicClient()

    def run(self, chapter_id: str, chapter_seed_text: str, retrieved_context: str = "") -> str:
        system = (
            "You are drafting a professional legal transcription book chapter. "
            "Obey the style sheet and avoid banned phrases."
        )
        user_prompt = self.prompt_template.format(
            chapter_id=chapter_id,
            chapter_seed_text=chapter_seed_text,
            retrieved_context=retrieved_context,
            style_sheet=self.style_sheet,
            banned_phrases=self.banned_phrases,
        )
        output = self.client.complete(
            model=settings.models.draft_model,
            messages=[Message(role="user", content=user_prompt)],
            system=system,
            temperature=0.3,
        )
        write_log(f"draft_chapter_{chapter_id}", output)
        return output
