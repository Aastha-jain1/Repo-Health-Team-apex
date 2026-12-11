
"""Premium AI-style repository recommendations."""

import html
import streamlit as st


def render_recommendations(issues: list) -> None:
    recommendations = [
        issue for issue in issues
        if str(issue.get("severity", "")).lower() != "passed"
    ]

    st.markdown("### 💡 Recommended Actions")
    st.caption(
        "Prioritized suggestions to improve your repository's health and security."
    )

    if not recommendations:
        st.success("Excellent! No recommendations needed. Your repository looks healthy.")
        return

    for index, issue in enumerate(recommendations, start=1):
        severity = str(issue.get("severity", "Info")).capitalize()
        title = html.escape(str(issue.get("title", "Improvement needed")))
        category = html.escape(str(issue.get("category", "General")))
        recommendation = html.escape(
            str(issue.get("recommendation", "Review this finding."))
        )
        description = html.escape(str(issue.get("description", "")))

        colors = {
            "Critical": "#F87171",
            "High": "#F87171",
            "Warning": "#FBBF24",
            "Medium": "#FBBF24",
            "Low": "#60A5FA",
        }
        color = colors.get(severity, "#94A3B8")

        with st.expander(f" {index}. {title} — {severity}"):
            st.markdown(
                f"""
                <div style="
                    background:#111C2F;
                    border-left:4px solid {color};
                    border-radius:10px;
                    padding:16px;
                    margin-bottom:10px;
                ">
                    <div style="color:{color};font-size:12px;
                                font-weight:700;">
                        {severity.upper()} · {category}
                    </div>
                    <p style="color:#CBD5E1;margin-top:10px;">
                        {description}
                    </p>
                    <div style="color:#34D399;font-weight:700;">
                        Suggested Action
                    </div>
                    <p style="color:#F1F5F9;margin-bottom:0;">
                        {recommendation}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
