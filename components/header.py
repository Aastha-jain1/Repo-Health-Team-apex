"""Home page header: logo, title and short description."""

import streamlit as st


def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <div class="hero-logo">🩺</div>
            <div class="hero-title">Repo Health Checker</div>
            <p class="hero-sub">
                Scan any project folder and get an instant health score, clear
                issues and practical recommendations - before you open the code.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
