"""Clean local runtime cache folders."""

from pathlib import Path


CACHE_DIRS = [
    Path("data/ocr_cache"),
    Path("data/temp"),
]


def main() -> None:
    """Remove files from local cache folders."""
    for directory in CACHE_DIRS:
        if not directory.exists():
            continue
        for path in directory.iterdir():
            if path.name == ".gitkeep":
                continue
            if path.is_file():
                path.unlink()


if __name__ == "__main__":
    main()
