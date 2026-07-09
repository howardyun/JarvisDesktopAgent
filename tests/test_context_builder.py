from backend.vision.context_builder import build_context


def test_build_context() -> None:
    context = build_context(screen_text="text", active_window="window")
    assert context["screen_text"] == "text"
    assert context["active_window"] == "window"
