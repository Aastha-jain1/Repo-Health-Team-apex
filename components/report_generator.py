
"""Builds a professional downloadable HTML repository health report."""

from html import escape


def generate_html_report(data: dict) -> str:
    repository = escape(str(data.get("repository", "Unknown")))
    score = data.get("score", 0)
    grade = escape(str(data.get("grade", "N/A")))
    status = escape(str(data.get("status", "Unknown")))
    scan_time = escape(str(data.get("scan_time", "N/A")))

    stats = data.get("stats", {})
    issues = data.get("issues", [])

    passed = data.get("passed", 0)
    failed = data.get("failed", 0)
    warnings = data.get("warnings", 0)
    total = data.get("total_checks", len(issues))

    grade_colors = {
        "A": "#059669",
        "B": "#2563EB",
        "C": "#D97706",
        "D": "#EA580C",
        "F": "#DC2626",
    }
    grade_color = grade_colors.get(grade[:1].upper(), "#64748B")

    issue_rows = ""

    for issue in issues:
        severity = str(issue.get("severity", "Info")).capitalize()
        title = escape(str(issue.get("title", "Untitled")))
        category = escape(str(issue.get("category", "General")))
        description = escape(str(issue.get("description", "")))
        recommendation = escape(
            str(issue.get("recommendation", ""))
        )

        colors = {
            "Critical": "#FEE2E2",
            "High": "#FEE2E2",
            "Warning": "#FEF3C7",
            "Medium": "#FEF3C7",
            "Low": "#DBEAFE",
            "Passed": "#D1FAE5",
        }
        color = colors.get(severity, "#E2E8F0")

        issue_rows += f"""
        <tr>
            <td>{title}</td>
            <td>{category}</td>
            <td>
                <span style="background:{color};padding:5px 10px;
                             border-radius:20px;font-weight:bold;">
                    {escape(severity)}
                </span>
            </td>
            <td>{description}</td>
            <td>{recommendation}</td>
        </tr>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Repository Health Report - {repository}</title>
<style>
    body {{
        margin: 0;
        padding: 35px;
        background: #F1F5F9;
        color: #1E293B;
        font-family: Arial, sans-serif;
    }}
    .container {{
        max-width: 1100px;
        margin: auto;
        background: white;
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 8px 30px rgba(15,23,42,.08);
    }}
    .header {{
        background: #0B1120;
        color: white;
        padding: 35px;
    }}
    .header h1 {{ margin: 0 0 10px; }}
    .header p {{ color: #94A3B8; }}
    .content {{ padding: 30px; }}
    .score {{
        background: #EFF6FF;
        border-left: 6px solid {grade_color};
        padding: 22px;
        border-radius: 12px;
        margin-bottom: 25px;
    }}
    .score strong {{ font-size: 32px; color: #0F172A; }}
    .grid {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 15px;
        margin: 25px 0;
    }}
    .card {{
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        padding: 18px;
        border-radius: 12px;
    }}
    .card small {{ color: #64748B; }}
    .card h2 {{ margin: 8px 0 0; }}
    table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
    }}
    th {{
        background: #17243A;
        color: white;
        text-align: left;
    }}
    th, td {{
        padding: 12px;
        border: 1px solid #E2E8F0;
        vertical-align: top;
    }}
    tr:nth-child(even) {{ background: #F8FAFC; }}
    .footer {{
        background: #0B1120;
        color: #94A3B8;
        padding: 20px;
        text-align: center;
        font-size: 12px;
    }}
    @media (max-width: 700px) {{
        body {{ padding: 10px; }}
        .grid {{ grid-template-columns: repeat(2, 1fr); }}
        .content {{ padding: 15px; }}
    }}
    @media print {{
        body {{ background: white; padding: 0; }}
        .container {{ box-shadow: none; }}
    }}
</style>
</head>
<body>
<div class="container">

    <div class="header">
        <h1>🛡️ Repository Health Report</h1>
        <p>Repo Health Checker | Repository Analytics & Security Audit</p>
        <p>Repository: <strong>{repository}</strong></p>
        <p>Scan Time: {scan_time}</p>
    </div>

    <div class="content">
        <div class="score">
            <small>OVERALL REPOSITORY HEALTH</small><br>
            <strong>{escape(str(score))}/100</strong>
            <span style="color:{grade_color};font-weight:bold;">
                &nbsp; Grade {grade}
            </span>
            <p>Status: {status}</p>
        </div>

        <h2>Scan Overview</h2>
        <div class="grid">
            <div class="card">
                <small>Total Checks</small>
                <h2>{escape(str(total))}</h2>
            </div>
            <div class="card">
                <small>Passed</small>
                <h2 style="color:#059669;">{escape(str(passed))}</h2>
            </div>
            <div class="card">
                <small>Failed</small>
                <h2 style="color:#DC2626;">{escape(str(failed))}</h2>
            </div>
            <div class="card">
                <small>Warnings</small>
                <h2 style="color:#D97706;">{escape(str(warnings))}</h2>
            </div>
            <div class="card">
                <small>Repository Size</small>
                <h2>{escape(str(stats.get("size_mb", "N/A")))} MB</h2>
            </div>
            <div class="card">
                <small>Files / Folders</small>
                <h2>{escape(str(stats.get("files", 0)))} / {escape(str(stats.get("folders", 0)))}</h2>
            </div>
        </div>

        <h2>Detailed Findings</h2>
        <table>
            <thead>
                <tr>
                    <th>Finding</th>
                    <th>Category</th>
                    <th>Severity</th>
                    <th>Description</th>
                    <th>Recommendation</th>
                </tr>
            </thead>
            <tbody>
                {issue_rows if issue_rows else
                 '<tr><td colspan="5">No findings available.</td></tr>'}
            </tbody>
        </table>

        <h2>Security Note</h2>
        <p>
            Security findings are based on automated pattern checks.
            This report is not a guarantee that the repository is free
            from vulnerabilities or exposed secrets. Review findings
            manually before making security decisions.
        </p>
    </div>

    <div class="footer">
        Generated by Repo Health Checker | Automated Repository Analysis
    </div>
</div>
</body>
</html>"""
