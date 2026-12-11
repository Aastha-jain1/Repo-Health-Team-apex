
"""Colour-coded issue cards for repository findings."""

import html
import streamlit as st


def render_issues(issues: list) -> None:
    if not issues:
        st.success("No issues found. Your repository looks healthy!")
        return

    for issue in issues:
        severity = str(issue.get("severity", "Info")).capitalize()

        styles = {
            "Critical": ("#451A1A", "#F87171", "🔴"),
            "High": ("#451A1A", "#F87171", "🔴"),
            "Warning": ("#422006", "#FBBF24", "🟡"),
            "Medium": ("#422006", "#FBBF24", "🟡"),
            "Low": ("#422006", "#FBBF24", "🟡"),
            "Passed": ("#064E3B", "#34D399", "🟢"),
        }

        background, accent, icon = styles.get(
            severity, ("#17243A", "#60A5FA", "ℹ️")
        )

        title = html.escape(str(issue.get("title", "Untitled")))
        category = html.escape(str(issue.get("category", "General")))
        description = html.escape(str(issue.get("description", "")))
        recommendation = html.escape(
            str(issue.get("recommendation", ""))
        )

        st.markdown(
            f"""
            <div style="
                background:#111C2F;
                border:1px solid #26364D;
                border-left:5px solid {accent};
                border-radius:13px;
                padding:18px 20px;
                margin-bottom:14px;
            ">
                <div style="
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                    gap:12px;
                    flex-wrap:wrap;
                ">
                    <span style="color:#F1F5F9;font-size:16px;
                                 font-weight:700;">
                        {icon} {title}
                    </span>
                    <span style="
                        background:{background};
                        color:{accent};
                        padding:5px 12px;
                        border-radius:20px;
                        font-size:12px;
                        font-weight:700;
                    ">{severity}</span>
                </div>
                <p style="color:#60A5FA;font-size:12px;
                          margin:12px 0 6px;">
                    {category}
                </p>
                <p style="color:#CBD5E1;font-size:14px;">
                    {description}
                </p>
                <p style="color:#34D399;font-size:13px;
                          margin-bottom:0;">
                    <b>Recommendation:</b> {recommendation}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
