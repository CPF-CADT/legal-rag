# LegalRAG Ground Truth Studio

Cross-platform (Windows, macOS, Linux) web UI for browsing Cambodian legal books & articles and creating ground-truth JSONL annotations in `data/judgement/appendix.json`.

Requires **only Python 3.10+** (zero third-party Python packages needed).

## Quick Start

### Windows
- **Double-click** `apps\ground_truth_studio\start.bat`
- Or run in PowerShell / Command Prompt from the repository root:
  ```powershell
  python -m apps.ground_truth_studio.server --open
  ```

### macOS
- **Double-click** `apps/ground_truth_studio/start.command` (or run `chmod +x apps/ground_truth_studio/start.command apps/ground_truth_studio/start.sh` once)
- Or run in Terminal from the repository root:
  ```bash
  ./apps/ground_truth_studio/start.sh
  ```

### Linux
```bash
./apps/ground_truth_studio/start.sh
```
Or directly with Python:
```bash
python3 -m apps.ground_truth_studio.server --open
```

## CLI Options
```bash
python -m apps.ground_truth_studio.server --host 127.0.0.1 --port 8088 --open
```
- `--host` — Bind address (default: `127.0.0.1`, or `0.0.0.0` for LAN access)
- `--port` — Preferred port (default: `8088`; automatically tries next available port if busy)
- `--appendix` — Output file path (default: `data/judgement/appendix.json`)
- `--open` — Automatically opens your default web browser

## Shortcuts
- `Ctrl+K` (Windows/Linux) or `Cmd+K` (macOS): Focus global article search
- `Ctrl+S` (Windows/Linux) or `Cmd+S` (macOS): Save current Ground Truth entry (when sidebar is open)
- `Esc`: Close article preview modal or narrow-window sidebar drawer
