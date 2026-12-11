"""Adapt the existing scanner objects into a JSON-friendly API report."""

from datetime import datetime, timezone
from pathlib import Path

from checks import Findings, review
from inventory import collect
from render import report_text


def _paths(paths):
    return [path.as_posix() for path in paths]


def build_report(root: Path) -> dict:
    """Run all existing checks and return structured, serializable findings."""
    findings: Findings = review(collect(root))
    sizes = findings.size_checks
    inventory = findings.inventory
    report = {
        "repository": {"name": root.name or str(root), "path": str(root)},
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "root_files": {
            "readme": findings.root_checks.readme.as_posix() if findings.root_checks.readme else None,
            "license": findings.root_checks.license.as_posix() if findings.root_checks.license else None,
            "gitignore": findings.root_checks.gitignore.as_posix() if findings.root_checks.gitignore else None,
            "found_count": findings.root_checks.count,
            "checked_count": 3,
        },
        "file_statistics": {
            "files": sizes.regular_count,
            "entries": sizes.candidates,
            "total_bytes": sizes.on_disk,
            "largest_file_bytes": sizes.largest,
            "oversized_count": len(sizes.over_limit),
            "oversized_files": [{"path": f.relative.as_posix(), "bytes": f.length} for f in sizes.over_limit],
        },
        "empty_files": _paths([item.relative for item in sizes.empty]),
        "environment_files": {
            "git_status_available": findings.env_checks.revision.available,
            "status_message": findings.env_checks.revision.note,
            "on_disk_only": _paths(findings.env_checks.on_disk_only),
            "committed_only": _paths(findings.env_checks.committed_only),
            "committed_and_on_disk": _paths(findings.env_checks.both),
        },
        "tests": {"folders": findings.test_checks.folders, "files": findings.test_checks.files},
        "dependencies": findings.dependency_checks.found,
        "git": {
            "repository": findings.git_checks.checkout,
            "installed": findings.git_checks.git_available,
            "head_readable": findings.git_checks.head_readable,
        },
        "security_findings": findings.security_checks.findings,
        "duplicate_groups": findings.duplicate_checks.groups,
        "coverage": {
            "folders_scanned": inventory.folders_read,
            "ignored_folders": _paths(inventory.ignored_folders),
            "symbolic_links": _paths(inventory.skipped_links),
            "special_entries": _paths(inventory.skipped_special),
            "read_errors": [{"path": p.relative.as_posix(), "operation": p.operation, "reason": p.reason} for p in inventory.problems],
        },
        "summary": {
            "status": "attention" if (inventory.problems or findings.security_checks.findings or sizes.over_limit or sizes.empty) else "healthy",
            "message": f"{findings.root_checks.count}/3 root files found; {sizes.regular_count} files; {len(findings.security_checks.findings)} security findings; {len(inventory.problems)} read errors.",
            "security_findings": len(findings.security_checks.findings),
            "duplicate_groups": len(findings.duplicate_checks.groups),
            "read_errors": len(inventory.problems),
        },
        "formatted_report": report_text(findings, full=True),
    }
    return report
