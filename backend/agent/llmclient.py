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
        self.model = model or os.getenv("LLM_MODEL_ID") or os.getenv("OPENAI_MODEL")
        api_key = api_key or os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
        base_url = base_url or os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL")
        timeout = timeout or int(os.getenv("LLM_TIMEOUT", "60"))

        if not self.model:
            raise ValueError("LLM model is required. Set LLM_MODEL_ID or OPENAI_MODEL.")
        if not api_key:
            raise ValueError("LLM API key is required. Set LLM_API_KEY or OPENAI_API_KEY.")

        client_kwargs: dict[str, Any] = {
            "api_key": api_key,
            "timeout": timeout,
        }
        if base_url:
            client_kwargs["base_url"] = base_url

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
