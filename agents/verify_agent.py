"""Stage 2 verification agent backed by ChatGPT + web search."""

from __future__ import annotations

from agents.common import read_prompt, write_log
from agents.provider_clients import Message, OpenAIClient
from app.config import settings


class VerifyAgent:
    def __init__(self) -> None:
        self.prompt_template = read_prompt("verify_prompt.md")
        self.client = OpenAIClient()

    def run(self, chapter_id: str, chapter_text: str, retrieved_context: str = "") -> str:
        prompt = self.prompt_template.format(
            chapter_id=chapter_id,
            chapter_text=chapter_text,
            retrieved_context=retrieved_context,
        )
        output = self.client.complete(
            model=settings.models.verify_model,
            messages=[Message(role="user", content=prompt)],
            web_search=True,
        )
        write_log(f"verify_chapter_{chapter_id}", output)
        return output
