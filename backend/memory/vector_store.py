"""Vector store placeholder."""


class VectorStore:
    """Stores embeddings and metadata."""

    def search(self, query: str, limit: int = 5) -> list[dict[str, object]]:
        """Search vector memory."""
        return []
