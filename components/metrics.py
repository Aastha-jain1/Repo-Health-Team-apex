"""Health score (st.metric) and statistics cards."""

import streamlit as st


def render_score_section(data: dict) -> None:
    # TODO (next prompt): st.metric + Plotly gauge side by side.
    st.metric("Repository Health Score", f"{data['score']}/100")


def render_stats_cards(data: dict) -> None:
    # TODO (next prompt): 7 styled cards (checks, passed, failed, warnings, size, files, folders).
    stats = data["stats"]
    st.write(
        f"Total {data['total_checks']} | Passed {data['passed']} | Failed {data['failed']} | "
        f"Warnings {data['warnings']} | {stats['size_mb']} MB | "
        f"{stats['files']} files | {stats['folders']} folders"
    )
