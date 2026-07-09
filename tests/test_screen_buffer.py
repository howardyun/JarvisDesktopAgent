from backend.observer.screen_buffer import ScreenBuffer, ScreenFrame


def test_screen_buffer_latest() -> None:
    buffer = ScreenBuffer(max_frames=2)
    frame = ScreenFrame(timestamp=1.0, image_path="screen.png", ocr_text="hello")
    buffer.add(frame)
    assert buffer.latest() == frame
