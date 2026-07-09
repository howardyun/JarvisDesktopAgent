"""Memory API routes."""

from fastapi import APIRouter


router = APIRouter()


@router.get("/")
def list_memories() -> dict[str, list[dict[str, str]]]:
    """Return memory records."""
    return {"items": []}
