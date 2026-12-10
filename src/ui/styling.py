"""Load local fonts and the RougeClasses stylesheet."""

import base64
from pathlib import Path

import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"


@st.cache_data(show_spinner=False)
def build_font_css() -> str:
    """Convert local font files into browser-readable CSS."""

    fonts = [
        ("IBM Plex Sans", "IBMPlexSans-Regular.ttf", 400),
        ("IBM Plex Sans", "IBMPlexSans-Medium.ttf", 500),
        ("IBM Plex Sans", "IBMPlexSans-SemiBold.ttf", 600),
        ("IBM Plex Sans", "IBMPlexSans-Bold.ttf", 700),
        ("IBM Plex Mono", "IBMPlexMono-Regular.ttf", 400),
    ]

    rules = []

    for family, filename, weight in fonts:
        font_path = FONTS_DIR / filename

        if not font_path.exists():
            continue

        encoded_font = base64.b64encode(font_path.read_bytes()).decode("utf-8")

        rules.append(
            f"""
            @font-face {{
                font-family: '{family}';
                src: url(
                    'data:font/ttf;base64,{encoded_font}'
                ) format('truetype');
                font-weight: {weight};
                font-style: normal;
                font-display: swap;
            }}
            """
        )

    return "\n".join(rules)


@st.cache_data(show_spinner=False)
def get_styles(css_mtime: float = 0.0) -> str:
    """Combine local fonts and the application stylesheet."""

    del css_mtime  # Cache key invalidates automatically when styles.css is modified.
    css_path = ASSETS_DIR / "styles.css"

    stylesheet = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

    return build_font_css() + "\n" + stylesheet


def apply_styles() -> None:
    """Apply the RougeClasses visual identity."""

    css_path = ASSETS_DIR / "styles.css"
    css_mtime = css_path.stat().st_mtime if css_path.exists() else 0.0

    st.markdown(
        f"<style>{get_styles(css_mtime)}</style>",
        unsafe_allow_html=True,
    )
