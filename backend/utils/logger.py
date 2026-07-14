"""Logging configuration — loads from configs/logging.yaml."""

from __future__ import annotations

import logging
import logging.config
import sys
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "configs" / "logging.yaml"


def setup_logging() -> None:
    """Configure logging from YAML file with fallback to basic config."""
    try:
        import yaml
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f)
            log_cfg = cfg.get("logging", {})

            level = log_cfg.get("level", "INFO")
            fmt = log_cfg.get("format", "%(asctime)s %(levelname)s %(name)s %(message)s")
            datefmt = log_cfg.get("datefmt", "%H:%M:%S")
            quiet_libs = log_cfg.get("quiet_libs", [])

            logging.basicConfig(
                level=level,
                format=fmt,
                datefmt=datefmt,
                stream=sys.stdout,
            )

            for lib in quiet_libs:
                logging.getLogger(lib).setLevel(logging.WARNING)
            return
    except Exception:
        pass

    # Fallback
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-5s [%(name)-24s] %(message)s",
        datefmt="%H:%M:%S",
        stream=sys.stdout,
    )


def get_logger(name: str) -> logging.Logger:
    """Return a logger for the given module name."""
    return logging.getLogger(name)
