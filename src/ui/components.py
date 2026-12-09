
"""Reusable RougeClasses interface components."""

from html import escape

import streamlit as st

from src.ui.theme import COLORS


def page_header(
    title: str,
    description: str,
    eyebrow: str = "ROUGECLASSES INTELLIGENCE",
) -> None:
    """Render a consistent page heading."""

    st.markdown(
        f"""
        <div class="rc-eyebrow">
            {escape(eyebrow)}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.title(title)

    st.caption(description)


def metric_card(
    label: str,
    value,
    description: str = "",
) -> None:
    """Render an analytical metric card."""

    st.markdown(
        f"""
        <div class="rc-metric-card">
            <div class="rc-metric-label">
                {escape(str(label))}
            </div>
            <div class="rc-metric-value">
                {escape(str(value))}
            </div>
            <div class="rc-metric-description">
                {escape(str(description))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_banner(
    title: str,
    description: str,
    status: str = "neutral",
) -> None:
    """Display an accessible analytical status."""

    status_colors = {
        "success": COLORS["sage_green"],
        "warning": COLORS["ochre"],
        "error": COLORS["muted_red"],
        "neutral": COLORS["graphite"],
        "primary": COLORS["deep_teal"],
    }

    color = status_colors.get(
        status,
        COLORS["graphite"],
    )

    st.markdown(
        f"""
        <div class="rc-status-banner"
             style="border-left-color: {color};">

            <div class="rc-status-title"
                 style="color: {color};">
                {escape(title)}
            </div>

            <div class="rc-status-description">
                {escape(description)}
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(
    title: str,
    description: str = "",
) -> None:
    """Render a consistent section heading."""

    st.subheader(title)

    if description:
        st.caption(description)


def format_number(value) -> str:
    """Format numeric dashboard values."""

    if value is None:
        return "Unavailable"

    if isinstance(value, int):
        return f"{value:,}"

    if isinstance(value, float):
        return f"{value:,.2f}"

    return str(value)


def empty_state(
    title: str,
    description: str,
) -> None:
    """Render a consistent empty state."""

    status_banner(
        title=title,
        description=description,
        status="neutral",
    )
