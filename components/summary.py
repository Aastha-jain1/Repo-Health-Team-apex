
"""Premium repository summary card."""

import html
import streamlit as st


def render_summary(data: dict) -> None:
    repository = html.escape(str(data.get("repository", "Unknown")))
    scan_time = html.escape(str(data.get("scan_time", "N/A")))
    status = html.escape(str(data.get("status", "Unknown")))
    grade = html.escape(str(data.get("grade", "N/A")))

    grade_colors = {
        "A": "#34D399",
        "B": "#60A5FA",
        "C": "#FBBF24",
        "D": "#FB923C",
        "F": "#F87171",
    }

    grade_color = grade_colors.get(grade[:1].upper(), "#94A3B8")

    st.markdown(
        f"""
        <div style="
            background:linear-gradient(135deg,#111C2F,#17243A);
            border:1px solid #26364D;
            border-radius:18px;
            padding:24px;
            margin:10px 0 22px 0;
        ">
            <div style="
                display:flex;
                justify-content:space-between;
                align-items:center;
                gap:16px;
                flex-wrap:wrap;
            ">
                <div>
                    <div style="color:#94A3B8;font-size:12px;
                                letter-spacing:1.5px;">
                        SCANNED REPOSITORY
                    </div>
                    <div style="color:#F1F5F9;font-size:23px;
                                font-weight:700;margin-top:7px;">
                        📁 {repository}
                    </div>
                </div>
                <div style="
                    background:#17243A;
                    border:1px solid {grade_color};
                    color:{grade_color};
                    border-radius:14px;
                    padding:12px 22px;
                    text-align:center;
                    min-width:90px;
                ">
                    <div style="font-size:11px;">HEALTH GRADE</div>
                    <div style="font-size:30px;font-weight:800;">
                        {grade}
                    </div>
                </div>
            </div>
            <hr style="border-color:#26364D;margin:20px 0;">
            <div style="
                display:grid;
                grid-template-columns:repeat(2,minmax(0,1fr));
                gap:18px;
            ">
                <div>
                    <div style="color:#94A3B8;font-size:12px;">SCAN TIME</div>
                    <div style="color:#F1F5F9;font-size:15px;
                                margin-top:5px;">🕒 {scan_time}</div>
                </div>
                <div>
                    <div style="color:#94A3B8;font-size:12px;">
                        OVERALL STATUS
                    </div>
                    <div style="color:#F1F5F9;font-size:15px;
                                margin-top:5px;">● {status}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
