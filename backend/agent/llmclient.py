"""OpenAI-compatible LLM client used by agent modules."""

from __future__ import annotations

import os
from typing import Any

from openai import OpenAI

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional local developer dependency
    load_dotenv = None

if load_dotenv is not None:
    load_dotenv()


class LlmClient:
    """Small chat-completions client with a stable `complete` method."""

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: int | None = None,
    ) -> None:
        self.model = (
            model
            or os.getenv("DEEPSEEK_MODEL")
            or os.getenv("LLM_MODEL_ID")
            or "deepseek-chat"
        )
        api_key_resolved = (
            api_key
            or os.getenv("DEEPSEEK_API_KEY")
            or os.getenv("LLM_API_KEY")
            or ""
        )
        base_url_resolved = (
            base_url
            or os.getenv("DEEPSEEK_BASE_URL")
            or os.getenv("LLM_BASE_URL")
            or ""
        )
        timeout_resolved = timeout or int(os.getenv("LLM_TIMEOUT", "60"))

        if not api_key_resolved:
            raise ValueError(
                "API key is required. Set DEEPSEEK_API_KEY in .env "
                "(or LLM_API_KEY / OPENAI_API_KEY)."
            )

        client_kwargs: dict[str, Any] = {
            "api_key": api_key_resolved,
            "timeout": timeout_resolved,
        }
        if base_url_resolved:
            client_kwargs["base_url"] = base_url_resolved

        self.client = OpenAI(**client_kwargs)

    def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.2,
    ) -> str:
        """Return a single non-streaming chat completion."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            stream=False,
        )
        return response.choices[0].message.content or ""

    def think(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.2,
    ) -> str:
        """Backward-compatible alias for older caller code."""
        return self.complete(messages=messages, temperature=temperature)


if __name__ == "__main__":
    llm_client = LlmClient()
    response_text = llm_client.complete(
        messages=[
            {"role": "system", "content": "You are a concise assistant."},
            {"role": "user", "content": "Say hello in one short sentence."},
        ],
        temperature=0.2,
    )
    print(response_text)
