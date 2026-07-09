# Jarvis Desktop Agent

Local desktop agent scaffold with a Python backend, observer pipeline, memory layer, permission guard, and a React desktop UI.

## Structure

- `backend/` contains the agent runtime, APIs, tools, memory, permissions, and utilities.
- `desktop/` contains the desktop client source.
- `configs/` contains YAML configuration files.
- `data/` stores runtime artifacts such as screenshots, OCR cache, memory, logs, and temp files.
- `scripts/` contains operational scripts.
- `tests/` contains test placeholders for the core modules.

## Getting Started

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Run the backend:

```bash
python scripts/run_backend.py
```

Run the desktop app from `desktop/`:

```bash
npm install
npm run dev
```
