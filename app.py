"""
Repo Health Checker - Dashboard entry point.

Run with:
    streamlit run app.py

This file only wires things together. Every visual piece lives in
components/, and the (mock) backend call lives in utils/scanner.py.
"""

import re
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

from components.charts import render_charts
from components.header import render_header
from components.input_panel import render_input_panel, validate_source
from components.issue_cards import render_issues
from components.metrics import render_score_section, render_stats_cards
from components.recommendations import render_recommendations
from components.report_generator import generate_html_report
from components.summary import render_summary
from utils.scanner import run_scan

# ---------------------------------------------------------------------------
# Page setup (must be the first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Repo Health Checker",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = Path(__file__).parent
CSS_FILE = BASE_DIR / "styles" / "style.css"

# Text shown on the progress bar while "scanning".
SCAN_STEPS = [
    (15, "Reading repository structure..."),
    (40, "Checking documentation files..."),
    (65, "Looking for sensitive files..."),
    (85, "Analysing file sizes..."),
    (100, "Calculating health score..."),
]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def load_css() -> None:
    """Inject styles/style.css into the page."""
    css = CSS_FILE.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def init_state() -> None:
    """Keep the last scan in session_state so it survives reruns."""
    st.session_state.setdefault("scan_result", None)


def run_scan_with_progress(source: dict) -> dict:
    """Show a spinner + progress bar while the scan runs, then return the result."""
    progress = st.progress(0, text="Scanning Repository...")
    with st.spinner("Scanning Repository..."):
        # The animation is cosmetic. With the real backend, the actual work
        # happens inside run_scan() below.
        for percent, message in SCAN_STEPS:
            progress.progress(percent, text=message)
            time.sleep(0.35)
        result = run_scan(source)
    progress.empty()
    return result


def report_file_name(repo_name: str) -> str:
    """Build a safe download name such as repo-health-sample-repo-2026-12-11.html."""
    slug = re.sub(r"[^a-z0-9]+", "-", repo_name.lower()).strip("-") or "report"
    return f"repo-health-{slug}-{datetime.now():%Y-%m-%d}.html"


# ---------------------------------------------------------------------------
# Page sections
# ---------------------------------------------------------------------------
def render_empty_state() -> None:
    """Friendly placeholder shown before the first scan."""
    st.markdown(
        """
        <div class="card empty-state">
            <div class="icon">🔍</div>
            <h3>No scan yet</h3>
            <p>Choose a repository above and click <b>Scan Repository</b>.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_report_tab(result: dict) -> None:
    """Download button for the generated HTML report."""
    st.subheader("Download report")
    st.write("Get a standalone HTML report you can share with your team.")
    st.download_button(
        label="⬇️ Download HTML Report",
        data=generate_html_report(result),
        file_name=report_file_name(result["repository"]),
        mime="text/html",
        type="primary",
    )


def render_dashboard(result: dict) -> None:
    """Draw every result section, grouped into tabs."""
    render_summary(result)

    tab_overview, tab_issues, tab_recs, tab_report = st.tabs(
        ["📊 Overview", "🐞 Issues", "💡 Recommendations", "📄 Report"]
    )
    with tab_overview:
        render_score_section(result)
        render_stats_cards(result)
        render_charts(result)
    with tab_issues:
        render_issues(result["issues"])
    with tab_recs:
        render_recommendations(result["issues"])
    with tab_report:
        render_report_tab(result)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    load_css()
    init_state()

    render_header()
    source = render_input_panel()

    # Scan button -> validate input -> run scan -> store result.
    if st.button("🔍 Scan Repository", type="primary"):
        error = validate_source(source)
        if error:
            st.error(error)
        else:
            try:
                st.session_state.scan_result = run_scan_with_progress(source)
            except Exception as exc:  # show a friendly message, not a stack trace
                st.error(f"Scan failed: {exc}")

    st.divider()

    result = st.session_state.scan_result
    if result is None:
        render_empty_state()
    else:
        render_dashboard(result)

    st.markdown(
        '<div class="footer">Repo Health Checker · Hackathon build</div>',
        unsafe_allow_html=True,
    )


main()
