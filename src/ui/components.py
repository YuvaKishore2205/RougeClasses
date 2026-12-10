"""Reusable RougeClasses interface components."""

from html import escape

import streamlit as st

from src.ui.theme import COLORS


_ICONS = {
    "users": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
        '<circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
        "</svg>"
    ),
    "clipboard": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="8" y="2" width="8" height="4" rx="1" ry="1"/>'
        '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>'
        '<path d="M12 11h4"/><path d="M12 16h4"/>'
        '<path d="M8 11h.01"/><path d="M8 16h.01"/>'
        "</svg>"
    ),
    "activity": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>'
        "</svg>"
    ),
    "layers": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
        '<polyline points="2 17 12 22 22 17"/>'
        '<polyline points="2 12 12 17 22 12"/>'
        "</svg>"
    ),
    "target": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<circle cx="12" cy="12" r="6"/>'
        '<circle cx="12" cy="12" r="2"/>'
        "</svg>"
    ),
    "alert": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<line x1="12" y1="8" x2="12" y2="12"/>'
        '<line x1="12" y1="16" x2="12.01" y2="16"/>'
        "</svg>"
    ),
    "clock": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<polyline points="12 6 12 12 16 14"/>'
        "</svg>"
    ),
    "check": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<polyline points="22 4 12 14.01 9 11.01"/>'
        "</svg>"
    ),
}


def page_header(
    title: str,
    description: str,
    eyebrow: str = "",
    context_items: list[tuple[str, str]] | None = None,
) -> None:
    """Render a concise, reference-aligned page heading with optional context pills."""

    del eyebrow

    pills_html = ""
    if context_items:
        pills = "".join(
            f'<div class="rc-context-pill">'
            f'<div class="rc-context-pill-label">{escape(str(label))}</div>'
            f'<div class="rc-context-pill-value">{escape(str(value))}</div>'
            f"</div>"
            for label, value in context_items
        )
        pills_html = f'<div class="rc-context-pills">{pills}</div>'

    html = (
        '<div class="rc-page-header">'
        '<div class="rc-page-header-main">'
        f'<h1 class="rc-page-title">{escape(title)}</h1>'
        f'<div class="rc-page-subtitle">{escape(description)}</div>'
        "</div>"
        f"{pills_html}"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def metric_card(
    label: str,
    value,
    description: str = "",
    icon: str = "activity",
    delta: str = "",
    delta_tone: str = "neutral",
) -> None:
    """Render a clean analytical KPI card aligned with the reference design."""

    icon_svg = _ICONS.get(icon, _ICONS["activity"])

    delta_html = ""
    if delta:
        tone_class = {
            "positive": "rc-delta-positive",
            "negative": "rc-delta-negative",
            "warning": "rc-delta-warning",
            "neutral": "rc-delta-neutral",
        }.get(delta_tone, "rc-delta-neutral")
        delta_html = f'<span class="rc-delta-pill {tone_class}">{escape(str(delta))}</span>'

    desc_html = (
        f'<div class="rc-metric-description">{escape(str(description))}</div>'
        if description
        else ""
    )

    html = (
        '<div class="rc-metric-card">'
        "<div>"
        '<div class="rc-metric-top">'
        f'<div class="rc-metric-icon">{icon_svg}</div>'
        f"{delta_html}"
        "</div>"
        f'<div class="rc-metric-label">{escape(str(label))}</div>'
        f'<div class="rc-metric-value">{escape(str(value))}</div>'
        "</div>"
        f"{desc_html}"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def card_header(title: str, meta: str = "") -> None:
    """Render a compact header inside a bordered container."""

    meta_html = f'<span class="rc-card-meta">{escape(meta)}</span>' if meta else ""
    html = (
        '<div class="rc-card-header">'
        f'<div class="rc-card-title">{escape(title)}</div>'
        f"{meta_html}"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def status_banner(
    title: str,
    description: str,
    status: str = "neutral",
) -> None:
    """Display an accessible analytical status banner."""

    status_colors = {
        "success": COLORS["sage_green"],
        "warning": COLORS["ochre"],
        "error": COLORS["muted_red"],
        "neutral": COLORS["graphite"],
        "primary": COLORS["deep_teal"],
    }
    color = status_colors.get(status, COLORS["graphite"])

    html = (
        f'<div class="rc-status-banner" style="border-left-color: {color};">'
        f'<div class="rc-status-title" style="color: {color};">{escape(title)}</div>'
        f'<div class="rc-status-description">{escape(description)}</div>'
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def section_header(
    title: str,
    description: str = "",
) -> None:
    """Render a consistent section heading."""

    desc_html = (
        f'<div class="rc-section-subtitle">{escape(description)}</div>'
        if description
        else ""
    )
    html = (
        '<div class="rc-section-header">'
        f'<div class="rc-section-title">{escape(title)}</div>'
        f"{desc_html}"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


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
