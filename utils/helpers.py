"""Small helper functions shared by every component."""

from datetime import datetime

# Backend severities -> the three colour groups used in the UI.
CRITICAL_LEVELS = {"critical", "high"}
WARNING_LEVELS = {"warning", "medium", "low"}


def severity_group(severity: str) -> str:
    """Return 'critical' (red), 'warning' (yellow) or 'passed' (green)."""
    level = str(severity).strip().lower()
    if level in CRITICAL_LEVELS:
        return "critical"
    if level in WARNING_LEVELS:
        return "warning"
    return "passed"


def grade_from_score(score: int) -> str:
    """Turn a 0-100 score into a letter grade."""
    if score >= 95:
        return "A+"
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def status_from_score(score: int) -> str:
    """Overall status label shown in the repository summary."""
    if score >= 90:
        return "Healthy"
    if score >= 70:
        return "Needs Attention"
    return "At Risk"


def normalize_result(raw: dict) -> dict:
    """
    Fill in any field the backend did not send, so components never crash.

    The backend only has to send what it knows. For example the minimal
    JSON {"repository", "score", "passed", "failed", "warnings", "issues"}
    works fine - everything else gets a sensible default here.
    """
    data = dict(raw)
    data["issues"] = list(data.get("issues", []))
    data["repository"] = data.get("repository", "Unknown Repository")
    data["score"] = int(data.get("score", 0))
    data["grade"] = data.get("grade") or grade_from_score(data["score"])
    data["status"] = data.get("status") or status_from_score(data["score"])
    data["scan_time"] = data.get("scan_time") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for key in ("passed", "failed", "warnings"):
        data[key] = int(data.get(key, 0))
    data["total_checks"] = int(
        data.get("total_checks") or data["passed"] + data["failed"] + data["warnings"]
    )

    stats = data.get("stats") or {}
    data["stats"] = {
        "size_mb": stats.get("size_mb", 0),
        "files": stats.get("files", 0),
        "folders": stats.get("folders", 0),
    }
    return data
