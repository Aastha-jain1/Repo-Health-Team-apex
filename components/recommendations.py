"""AI-style recommendations shown as expandable cards."""

import streamlit as st


def render_recommendations(issues: list) -> None:
    # TODO (next prompt): st.expander per recommendation.
    for issue in issues:
        if issue["severity"].lower() != "passed":
            st.write(f"✔ {issue['recommendation']}")
