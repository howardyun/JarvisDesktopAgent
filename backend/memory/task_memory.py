"""Task memory helpers."""


class TaskMemory:
    """Stores task-level memories."""

    def remember(self, task_id: str, note: str) -> dict[str, str]:
        """Record a task note."""
        return {"task_id": task_id, "note": note}
