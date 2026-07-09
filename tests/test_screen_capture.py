from backend.observer.screen_capture import ScreenCapture


def test_screen_capture_placeholder() -> None:
    capture = ScreenCapture()
    assert capture.capture() is None
