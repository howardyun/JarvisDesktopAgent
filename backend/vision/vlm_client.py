"""Vision-language model client — DeepSeek-compatible streaming chat."""

from __future__ import annotations

import logging
import os

# Load .env before reading env vars
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from openai import AsyncOpenAI

logger = logging.getLogger("jarvis.vision.vlm")

_client: AsyncOpenAI | None = None


class VlmClient:
    """Streaming LLM client for DeepSeek (OpenAI-compatible API)."""

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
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
            or "https://api.deepseek.com"
        )

        if not api_key_resolved:
            raise ValueError(
                "API key is required. Set DEEPSEEK_API_KEY in .env "
                "(or LLM_API_KEY / OPENAI_API_KEY)."
            )

        global _client
        _client = AsyncOpenAI(api_key=api_key_resolved, base_url=base_url_resolved)

    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ):
        """Stream tokens from the LLM given a message list."""
        if _client is None:
            yield "[Error] VlmClient not initialized."
            return

        try:
            stream = await _client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta
                if delta.content:
                    yield delta.content
        except Exception as e:
            err_msg = str(e)
            if "401" in err_msg or "Incorrect API key" in err_msg:
                yield "[Error] Invalid API key."
            elif "429" in err_msg:
                yield "[Error] Rate limited. Please wait and retry."
            else:
                logger.exception("LLM call failed")
                yield f"[Error] {err_msg[:200]}"

    def describe_image(self, image_bytes: bytes) -> str:
        """VLM image description placeholder (not implemented)."""
        return ""
