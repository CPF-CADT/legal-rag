"""Load notebook definitions without executing the full data pipeline."""

import json
from pathlib import Path
from typing import Any


def load_tagged_cells(path: Path, tag: str) -> dict[str, Any]:
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    namespace: dict[str, Any] = {"__name__": path.stem}
    for index, cell in enumerate(cells):
        if cell["cell_type"] == "code" and tag in cell["metadata"].get("tags", []):
            source = "".join(cell["source"])
            exec(compile(source, f"{path}#cell-{index}", "exec"), namespace)
    return namespace
