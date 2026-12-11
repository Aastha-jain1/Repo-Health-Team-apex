"""Builds the downloadable HTML report."""

from html import escape


def generate_html_report(data: dict) -> str:
    # TODO (next prompt): full professional report (tables, colours, summary, footer).
    return (
        "<html><body>"
        f"<h1>Repo Health Report - {escape(data['repository'])}</h1>"
        f"<p>Score: {data['score']}/100 ({escape(data['grade'])})</p>"
        "</body></html>"
    )
