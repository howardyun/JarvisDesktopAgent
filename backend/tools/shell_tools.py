"""Shell tool placeholders."""

import subprocess


def run_command(command: list[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
    """Run a command and capture text output."""
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
