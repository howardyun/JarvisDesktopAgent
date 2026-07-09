"""Tool registry for backend actions."""

from collections.abc import Callable


class ToolRegistry:
    """Registers named callables."""

    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., object]] = {}

    def register(self, name: str, tool: Callable[..., object]) -> None:
        """Register a tool by name."""
        self._tools[name] = tool

    def get(self, name: str) -> Callable[..., object] | None:
        """Return a registered tool."""
        return self._tools.get(name)
