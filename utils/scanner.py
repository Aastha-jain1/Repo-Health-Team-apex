
"""Connect the Streamlit dashboard to the real FastAPI scanner."""

from pathlib import Path
import httpx

from utils.helpers import normalize_result, grade_from_score, status_from_score
from utils.mock_data import get_mock_scan_result

API_URL = "http://127.0.0.1:8000"


def _repo_name_from_source(source):
    value = source.get("value")

    if source.get("type") == "zip" and value is not None:
        return Path(value.name).stem

    if source.get("type") == "path" and value:
        return Path(value).name or "Local Repository"

    return "Sample Repo"


def _count(value):
    if isinstance(value, int):
        return value
    if isinstance(value, (list, tuple, dict, set)):
        return len(value)
    return 0


def _make_issue(title, severity, description, recommendation, category="Repository"):
    return {
        "title": title,
        "severity": severity,
        "category": category,
        "description": description,
        "recommendation": recommendation,
    }


def _convert_report(report):
    """Convert the FastAPI report into the dashboard's expected format."""

    issues = []
    passed = 0
    failed = 0
    warnings = 0

    def add(title, severity, description, recommendation, category="Repository"):
        nonlocal passed, failed, warnings

        issues.append(
            _make_issue(title, severity, description, recommendation, category)
        )

        if severity.lower() in ("critical", "high"):
            failed += 1
        elif severity.lower() in ("warning", "medium", "low"):
            warnings += 1
        else:
            passed += 1

    # Root files
    root_files = report.get("root_files", {})

    for key, label in (
        ("readme", "README"),
        ("license", "LICENSE"),
        ("gitignore", ".gitignore"),
    ):
        if root_files.get(key):
            add(
                f"{label} file found",
                "Passed",
                f"{label} is present in the repository root.",
                "No action required.",
            )
        else:
            add(
                f"{label} file missing",
                "Warning",
                f"{label} was not found in the repository root.",
                f"Add a {label} file to the repository.",
            )

    # File statistics
    file_stats = report.get("file_statistics", {})
    oversized = file_stats.get("oversized_files", [])

    if oversized:
        for item in oversized:
            add(
                "Oversized file",
                "Warning",
                f"{item.get('path', 'Unknown file')} is larger than the recommended limit.",
                "Review whether this file can be reduced or split.",
                "File Size",
            )
    else:
        add(
            "File sizes checked",
            "Passed",
            "No oversized files were detected.",
            "No action required.",
            "File Size",
        )

    # Empty files
    empty_files = report.get("empty_files", [])

    if empty_files:
        for filename in empty_files:
            add(
                "Empty file detected",
                "Warning",
                f"{filename} is empty.",
                "Remove it if unnecessary or add the required content.",
                "File Size",
            )
    else:
        add(
            "Empty file check",
            "Passed",
            "No empty files were detected.",
            "No action required.",
            "File Size",
        )

    # Environment files
    env = report.get("environment_files", {})
    exposed = (
        env.get("on_disk_only", [])
        + env.get("committed_only", [])
        + env.get("committed_and_on_disk", [])
    )

    if exposed:
        for filename in exposed:
            severity = (
                "Critical"
                if filename in env.get("committed_only", [])
                or filename in env.get("committed_and_on_disk", [])
                else "High"
            )
            add(
                "Environment file detected",
                severity,
                f"Sensitive environment file found: {filename}. Its contents were not read.",
                "Check that this file is excluded from version control and rotate any exposed credentials.",
                "Security",
            )
    else:
        add(
            "Environment file check",
            "Passed",
            "No environment files were detected.",
            "No action required.",
            "Security",
        )

    # Tests
    tests = report.get("tests", {})
    test_folders = _count(tests.get("folders"))
    test_files = _count(tests.get("files"))

    if test_folders or test_files:
        add(
            "Tests detected",
            "Passed",
            f"Found {test_folders} test folders and {test_files} test files.",
            "Continue maintaining and running your tests.",
            "Testing",
        )
    else:
        add(
            "No tests detected",
            "Warning",
            "No test folders or test files were detected.",
            "Add automated tests to improve reliability.",
            "Testing",
        )

    # Dependencies
    dependencies = report.get("dependencies", [])

    if _count(dependencies):
        add(
            "Dependency files detected",
            "Passed",
            f"Found {_count(dependencies)} dependency file(s).",
            "Keep dependencies documented and up to date.",
            "Dependencies",
        )
    else:
        add(
            "No dependency files detected",
            "Warning",
            "No supported dependency manifest was detected.",
            "Add a dependency manifest if your project uses external packages.",
            "Dependencies",
        )

    # Git hygiene
    git = report.get("git", {})

    if git.get("repository") and git.get("installed") and git.get("head_readable"):
        add(
            "Git repository healthy",
            "Passed",
            "Git repository and HEAD are readable.",
            "No action required.",
            "Git",
        )
    else:
        add(
            "Git hygiene needs attention",
            "Warning",
            "The repository, Git executable, or HEAD could not be fully verified.",
            "Check that Git is installed and the repository has a valid commit.",
            "Git",
        )

    # Security findings
    security_findings = report.get("security_findings", [])

    for finding in security_findings:
        description = str(finding)
        add(
            "Potential security risk",
            "High",
            description,
            "Review the flagged location. Never commit credentials or private keys.",
            "Security",
        )

    if not security_findings:
        add(
            "Security pattern check",
            "Passed",
            "No suspicious secret patterns were detected by the scanner.",
            "Continue using secret-management best practices.",
            "Security",
        )

    # Duplicate files
    duplicate_groups = report.get("duplicate_groups", [])

    if duplicate_groups:
        for group in duplicate_groups:
            add(
                "Duplicate files detected",
                "Warning",
                str(group),
                "Review duplicate files and remove unnecessary copies.",
                "Duplicates",
            )
    else:
        add(
            "Duplicate file check",
            "Passed",
            "No duplicate file groups were detected.",
            "No action required.",
            "Duplicates",
        )

    # Scan coverage
    coverage = report.get("coverage", {})
    read_errors = coverage.get("read_errors", [])

    if read_errors:
        add(
            "Some files could not be read",
            "Warning",
            f"{len(read_errors)} read error(s) occurred during scanning.",
            "Check file permissions and rerun the scan.",
            "Coverage",
        )
    else:
        add(
            "Scan coverage",
            "Passed",
            f"Successfully scanned {coverage.get('folders_scanned', 0)} folders without read errors.",
            "No action required.",
            "Coverage",
        )

    total_checks = passed + failed + warnings
    score = round(((passed + warnings * 0.5) / total_checks) * 100) if total_checks else 0

    repository = report.get("repository", {})
    file_stats = report.get("file_statistics", {})

    size_mb = round(file_stats.get("total_bytes", 0) / (1024 * 1024), 2)

    return normalize_result({
        "repository": repository.get("name", "Unknown Repository"),
        "scan_time": report.get("scanned_at", ""),
        "score": score,
        "grade": grade_from_score(score),
        "status": status_from_score(score),
        "total_checks": total_checks,
        "passed": passed,
        "failed": failed,
        "warnings": warnings,
        "stats": {
            "size_mb": size_mb,
            "files": file_stats.get("files", 0),
            "folders": coverage.get("folders_scanned", 0),
        },
        "issues": issues,
    })


def run_scan(source):
    """Run either demo data or a real scan through FastAPI."""

    if source.get("demo"):
        raw = get_mock_scan_result(_repo_name_from_source(source))
        return normalize_result(raw)

    if source.get("type") != "path":
        raise ValueError("Real scanning currently supports local folder paths only.")

    try:
        response = httpx.post(
            f"{API_URL}/scan",
            json={"path": source["value"]},
            timeout=120.0,
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        try:
            detail = exc.response.json().get("detail", exc.response.text)
        except ValueError:
            detail = exc.response.text
        raise ValueError(f"Scanner API error ({exc.response.status_code}): {detail}") from exc
    except httpx.RequestError as exc:
        raise ValueError(
            "Could not connect to the scanner API. Make sure the FastAPI server is running."
        ) from exc

    result = response.json()
    return _convert_report(result["report"])
