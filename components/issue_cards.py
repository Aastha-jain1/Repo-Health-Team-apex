"""Colour-coded issue cards (green = passed, yellow = warning, red = critical)."""

import streamlit as st


def render_issues(issues: list) -> None:
    # TODO (next prompt): styled HTML cards with title, severity, description, recommendation.
    for issue in issues:
        st.write(f"**{issue['title']}** - {issue['severity']}")
