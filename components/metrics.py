
"""Premium health score and repository statistics cards."""

import streamlit as st


def render_score_section(data: dict) -> None:
    score = int(data.get("score", 0))

    if score >= 90:
        status = "Excellent"
    elif score >= 75:
        status = "Good"
    elif score >= 50:
        status = "Needs Improvement"
    else:
        status = "At Risk"

    st.markdown("### Repository Health")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.metric(
            label="Repository Health Score",
            value=f"{score}/100",
            delta=status,
        )

    with col2:
        st.metric(
            label="Total Checks",
            value=data.get("total_checks", 0),
        )


def render_stats_cards(data: dict) -> None:
    stats = data.get("stats", {})

    cards = [
        ("Passed Checks", data.get("passed", 0)),
        ("Failed Checks", data.get("failed", 0)),
        ("Warnings", data.get("warnings", 0)),
        ("Repository Size", f"{stats.get('size_mb', 0)} MB"),
        ("Total Files", stats.get("files", 0)),
        ("Total Folders", stats.get("folders", 0)),
    ]

    st.markdown("### Repository Statistics")

    first_row = st.columns(3)
    second_row = st.columns(3)

    for index, (label, value) in enumerate(cards):
        column = first_row[index] if index < 3 else second_row[index - 3]

        with column:
            st.metric(label=label, value=value)
