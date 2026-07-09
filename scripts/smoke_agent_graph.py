"""Real LLM smoke test for AgentGraphRuntime."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.agent.graph import AgentGraphRuntime
from backend.agent.llmclient import LlmClient
from backend.agent.planner import LlmPlanner
from backend.agent.reflection import LlmReflection
from backend.agent.router import LlmRouter
from backend.agent.state import AgentInput, ContextState


def main() -> None:
    llm_client = LlmClient()

    runtime = AgentGraphRuntime(
        planner=LlmPlanner(llm_client=llm_client),
        router=LlmRouter(llm_client=llm_client),
        reflection=LlmReflection(llm_client=llm_client),
        llm_client=llm_client,
    )


    output = runtime.run(
        AgentInput(
            session_id="sess_text_smoke",
            message="先不看图片，只做文本对话：用一句话说明你是谁。",
            context=ContextState(
                summary="当前正在做 Jarvis Agent 的真实 LLM 文本 smoke test。",
                visible_text="No screenshot or OCR input is attached in this test.",
            ),
        )
    )
    print(output)
    # print(output.model_dump_json(indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
