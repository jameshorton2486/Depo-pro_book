"""Test all three API keys with minimal requests."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.provider_clients import AnthropicClient, OpenAIClient, GeminiClient, Message, ProviderError
from app.config import settings


def test_anthropic() -> str | None:
    """Test ANTHROPIC_API_KEY. Returns error message or None if OK."""
    if not settings.provider.anthropic_api_key or not settings.provider.anthropic_api_key.strip():
        return "Key is missing or empty"
    try:
        client = AnthropicClient()
        result = client.complete(
            model=settings.models.draft_model,
            messages=[Message("user", "Reply with exactly: OK")],
            system="You are a test assistant.",
        )
        return None if "OK" in result else f"Unexpected response: {result[:80]}"
    except ProviderError as e:
        return str(e)
    except Exception as e:
        return str(e)


def test_openai() -> str | None:
    """Test OPENAI_API_KEY. Returns error message or None if OK."""
    if not settings.provider.openai_api_key or not settings.provider.openai_api_key.strip():
        return "Key is missing or empty"
    try:
        client = OpenAIClient()
        result = client.complete(
            model=settings.models.verify_model,
            messages=[Message("user", "Reply with exactly: OK")],
        )
        return None if result else "Empty response"
    except ProviderError as e:
        return str(e)
    except Exception as e:
        return str(e)


def test_gemini() -> str | None:
    """Test GEMINI_API_KEY. Returns error message or None if OK."""
    if not settings.provider.gemini_api_key or not settings.provider.gemini_api_key.strip():
        return "Key is missing or empty"
    try:
        client = GeminiClient()
        result = client.complete(
            model=settings.models.refine_model,
            system_instruction="You are a test assistant.",
            prompt="Reply with exactly: OK",
        )
        return None if "OK" in result else f"Unexpected response: {(result or '')[:80]}"
    except ProviderError as e:
        return str(e)
    except Exception as e:
        return str(e)


def main() -> None:
    print("Testing API keys...\n")

    results = [
        ("ANTHROPIC_API_KEY (Claude)", test_anthropic()),
        ("OPENAI_API_KEY (GPT)", test_openai()),
        ("GEMINI_API_KEY (Gemini)", test_gemini()),
    ]

    all_ok = True
    for name, err in results:
        if err:
            print(f"  {name}: FAIL - {err}")
            all_ok = False
        else:
            print(f"  {name}: OK")

    print()
    if all_ok:
        print("All 3 API keys are valid.")
    else:
        print("Some keys failed. Check .env and try again.")
        sys.exit(1)


if __name__ == "__main__":
    main()
