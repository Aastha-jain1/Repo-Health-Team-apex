"""Repository summary: name, scan time, status and grade."""

import streamlit as st


def render_summary(data: dict) -> None:
    # TODO (next prompt): styled summary card with a coloured grade badge.
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Repository", data["repository"])
    col2.metric("Scan Time", data["scan_time"])
    col3.metric("Overall Status", data["status"])
    col4.metric("Health Grade", data["grade"])
