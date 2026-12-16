from importlib.metadata import version
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_regex_requirement_is_exactly_pinned_to_installed_version():
    requirement = next(
        line.strip()
        for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip().lower().startswith("regex")
    )
    assert requirement == f"regex=={version('regex')}"
