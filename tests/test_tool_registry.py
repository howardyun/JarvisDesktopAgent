from backend.tools.tool_registry import ToolRegistry


def test_tool_registry_gets_registered_tool() -> None:
    registry = ToolRegistry()
    registry.register("echo", lambda value: value)
    tool = registry.get("echo")
    assert tool is not None
    assert tool("ok") == "ok"
