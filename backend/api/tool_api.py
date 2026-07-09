"""Tool API routes."""

from fastapi import APIRouter


router = APIRouter()


@router.get("/")
def list_tools() -> dict[str, list[str]]:
    """Return available tool names."""
    return {"tools": []}
