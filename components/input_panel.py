"""Repository input: ZIP upload, local path or GitHub URL (placeholder)."""

from pathlib import Path

import streamlit as st


def render_input_panel() -> dict:
    """Draw the three input options and return what the user chose."""
    st.subheader("Choose a repository")
    tab_zip, tab_path, tab_github = st.tabs(
        ["📦 Upload ZIP", "📁 Local path", "🐙 GitHub URL"]
    )

    with tab_zip:
        uploaded = st.file_uploader("Upload a repository as .zip", type=["zip"])
    with tab_path:
        path_text = st.text_input("Local repository path", placeholder="C:/projects/my-repo")
    with tab_github:
        github_url = st.text_input(
            "GitHub repository URL (coming soon)",
            placeholder="https://github.com/user/repo",
            disabled=True,
        )
        st.caption("GitHub scanning is a future feature.")

    demo = st.checkbox(
        "Use demo data (mock backend)",
        value=True,
        help="Skips input validation and shows sample results.",
    )

    # Decide which option is filled in (ZIP wins, then path, then GitHub).
    if uploaded is not None:
        return {"type": "zip", "value": uploaded, "demo": demo}
    if path_text.strip():
        return {"type": "path", "value": path_text.strip(), "demo": demo}
    return {"type": "github", "value": github_url, "demo": demo}


def validate_source(source: dict) -> str | None:
    """Return an error message, or None when the input is fine."""
    if source["demo"]:
        return None
    if source["type"] == "zip":
        return None
    if source["type"] == "path":
        if not Path(source["value"]).is_dir():
            return "That folder does not exist. Check the path and try again."
        return None
    return "Upload a ZIP file or enter a local folder path (GitHub is coming soon)."
