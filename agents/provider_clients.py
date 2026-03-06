"""Provider clients for Anthropic, OpenAI, and Gemini."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from app.config import settings


class ProviderError(RuntimeError):
    pass


@dataclass(slots=True)
class Message:
    role: str
    content: str


class AnthropicClient:
    def __init__(self) -> None:
        try:
            from anthropic import Anthropic
        except ImportError as exc:
            raise ProviderError("anthropic package is not installed") from exc

        if not settings.provider.anthropic_api_key:
            raise ProviderError("ANTHROPIC_API_KEY is missing")

        self.client = Anthropic(api_key=settings.provider.anthropic_api_key)

    def complete(self, model: str, messages: List[Message], system: str, temperature: float = 0.3) -> str:
        response = self.client.messages.create(
            model=model,
            max_tokens=4000,
            temperature=temperature,
            system=system,
            messages=[{"role": m.role, "content": m.content} for m in messages],
        )
        parts = [block.text for block in response.content if getattr(block, "type", "") == "text"]
        return "\n".join(parts).strip()


class OpenAIClient:
    def __init__(self) -> None:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ProviderError("openai package is not installed") from exc

        if not settings.provider.openai_api_key:
            raise ProviderError("OPENAI_API_KEY is missing")

        self.client = OpenAI(api_key=settings.provider.openai_api_key)

    def complete(self, model: str, messages: List[Message], web_search: bool = False) -> str:
        joined = "\n\n".join([f"{m.role.upper()}: {m.content}" for m in messages])
        tools: List[Dict[str, Any]] = []
        if web_search:
            tools.append({"type": "web_search_preview"})

        response = self.client.responses.create(
            model=model,
            input=joined,
            tools=tools,
        )
        return getattr(response, "output_text", "").strip()


class GeminiClient:
    def __init__(self) -> None:
        try:
            from google import genai
        except ImportError as exc:
            raise ProviderError("google-genai package is not installed") from exc

        if not settings.provider.gemini_api_key:
            raise ProviderError("GEMINI_API_KEY is missing")

        self._module = genai
        self.client = genai.Client(api_key=settings.provider.gemini_api_key)

    def complete(self, model: str, system_instruction: str, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=model,
            config=self._module.types.GenerateContentConfig(system_instruction=system_instruction),
            contents=prompt,
        )
        return (response.text or "").strip()
