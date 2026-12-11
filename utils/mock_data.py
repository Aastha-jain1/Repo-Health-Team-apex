"""
Mock backend output.

This is the JSON contract the dashboard is designed around.
When the real scanner is ready, only utils/scanner.py has to change.
"""

from datetime import datetime


def _passed(title: str, category: str, description: str) -> dict:
    """Build a 'Passed' check entry (keeps the list below short)."""
    return {
        "title": title,
        "severity": "Passed",
        "category": category,
        "description": description,
        "recommendation": "No action needed.",
    }


def get_mock_scan_result(repo_name: str = "Sample Repo") -> dict:
    """Return a complete sample scan result as a plain dict (JSON-like)."""
    issues = [
        # --- Problems (red / yellow) ---
        {
            "title": "LICENSE Missing",
            "severity": "High",
            "category": "Documentation",
            "description": "Repository has no LICENSE file, so others cannot legally reuse it.",
            "recommendation": "Add a LICENSE file (MIT or Apache-2.0 are common choices).",
        },
        {
            "title": ".env File Committed",
            "severity": "Critical",
            "category": "Security",
            "description": "A .env file is tracked in Git and may expose secrets.",
            "recommendation": "Remove it from Git history and add .env to .gitignore.",
        },
        {
            "title": "Large Files Detected",
            "severity": "Warning",
            "category": "Size",
            "description": "2 files are larger than 1 MiB and slow down cloning.",
            "recommendation": "Remove large files or move them to Git LFS.",
        },
        # --- Passed checks (green) ---
        _passed("README Found", "Documentation", "README.md exists at the repository root."),
        _passed("Contributing Guide Found", "Documentation", "CONTRIBUTING.md exists."),
        _passed("Changelog Found", "Documentation", "CHANGELOG.md exists."),
        _passed("Code of Conduct Found", "Documentation", "CODE_OF_CONDUCT.md exists."),
        _passed("Tests Folder Found", "Structure", "A tests/ folder was detected."),
        _passed("Source Folder Found", "Structure", "Code is organised under src/."),
        _passed("Dependency File Found", "Structure", "requirements.txt exists."),
        _passed("CI Workflow Found", "Structure", "GitHub Actions workflow detected."),
        _passed(".gitignore Found", "Security", ".gitignore exists at the root."),
        _passed("No Private Keys Found", "Security", "No private key files detected."),
        _passed("No Empty Files", "Size", "Every file has content."),
        _passed("Repository Size OK", "Size", "Total size is within a healthy range."),
        _passed("No Read Problems", "Scan", "Every folder could be read."),
        _passed("No Skipped Links", "Scan", "No symbolic links were skipped."),
    ]

    return {
        "repository": repo_name,
        "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "score": 92,
        "grade": "A",
        "status": "Healthy",
        "total_checks": 17,
        "passed": 14,
        "failed": 2,
        "warnings": 1,
        "stats": {"size_mb": 12.4, "files": 238, "folders": 31},
        "issues": issues,
    }
