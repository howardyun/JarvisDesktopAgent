"""Application entrypoint for the Jarvis Desktop Agent backend."""

from backend.server import create_app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8765, reload=True)
