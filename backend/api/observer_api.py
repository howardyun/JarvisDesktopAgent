"""Observer API routes."""

from fastapi import APIRouter


router = APIRouter()


@router.get("/status")
def observer_status() -> dict[str, str]:
    """Return observer status."""
    return {"status": "idle"}
