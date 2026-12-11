
"""Interactive dashboard charts without requiring Pandas."""

import streamlit as st
import plotly.graph_objects as go


def render_charts(data: dict) -> None:
    score = max(0, min(100, int(data.get("score", 0))))
    issues = data.get("issues", [])

    critical = sum(
        1 for issue in issues
        if str(issue.get("severity", "")).lower() in ("critical", "high")
    )

    warnings = sum(
        1 for issue in issues
        if str(issue.get("severity", "")).lower()
        in ("warning", "medium", "low")
    )

    passed = sum(
        1 for issue in issues
        if str(issue.get("severity", "")).lower() == "passed"
    )

    st.subheader("Repository Health Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Overall Health Score")

        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                number={
                    "suffix": "/100",
                    "font": {"color": "#F1F5F9"},
                },
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#3B82F6"},
                    "bgcolor": "#17243A",
                    "bordercolor": "#26364D",
                    "steps": [
                        {"range": [0, 50], "color": "#7F1D1D"},
                        {"range": [50, 75], "color": "#78350F"},
                        {"range": [75, 100], "color": "#064E3B"},
                    ],
                },
            )
        )

        gauge.update_layout(
            height=300,
            margin=dict(l=25, r=25, t=35, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font={"color": "#F1F5F9"},
        )

        st.plotly_chart(gauge, use_container_width=True)

    with col2:
        st.markdown("#### Check Breakdown")

        labels = ["Critical / High", "Warnings", "Passed"]
        values = [critical, warnings, passed]

        if sum(values) == 0:
            st.info("No issue breakdown is available.")
        else:
            pie = go.Figure(
                data=[
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0.62,
                        marker={
                            "colors": ["#F87171", "#FBBF24", "#34D399"]
                        },
                        textinfo="label+value",
                        textfont={"color": "#F1F5F9"},
                    )
                ]
            )

            pie.update_layout(
                height=300,
                margin=dict(l=10, r=10, t=20, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
            )

            st.plotly_chart(pie, use_container_width=True)

