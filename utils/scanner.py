"""
Single entry point between the dashboard and the backend scanner.

The dashboard only ever calls run_scan(source). To connect the real backend,
replace the body of run_scan() - nothing else in the project has to change.
"""

from pathlib import Path

from utils.helpers import normalize_result
from utils.mock_data import get_mock_scan_result


def _repo_name_from_source(source: dict) -> str:
    """Pick a friendly repository name from whatever the user provided."""
    value = source.get("value")
    if source.get("type") == "zip" and value is not None:
        return Path(value.name).stem
    if source.get("type") == "path" and value:
        return Path(value).name or "Local Repository"
    if source.get("type") == "github" and value:
        return value.rstrip("/").split("/")[-1] or "GitHub Repository"
    return "Sample Repo"


def run_scan(source: dict) -> dict:
    """
    Scan a repository and return the result as a dict.

    source = {"type": "zip" | "path" | "github", "value": ..., "demo": bool}
    """
    # TODO: call the real backend here and pass its JSON to normalize_result().
    raw = get_mock_scan_result(_repo_name_from_source(source))
    return normalize_result(raw)
