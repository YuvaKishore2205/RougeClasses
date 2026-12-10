"""Consistent presentation formatting utilities."""

from math import isfinite

import pandas as pd


NOT_AVAILABLE = "—"


def is_available(value) -> bool:

    if value is None or pd.isna(value):
        return False

    try:
        return isfinite(float(value))

    except (TypeError, ValueError, OverflowError):
        return False


def format_number(
    value,
    decimals: int = 0,
) -> str:

    if not is_available(value):
        return NOT_AVAILABLE

    return f"{float(value):,.{decimals}f}"


def format_percentage(
    value,
    decimals: int = 1,
) -> str:

    if not is_available(value):
        return NOT_AVAILABLE

    return f"{float(value):.{decimals}f}%"


def format_score(
    score,
    maximum,
) -> str:

    if not (
        is_available(score)
        and is_available(maximum)
    ):
        return NOT_AVAILABLE

    return (
        f"{format_number(score)} / "
        f"{format_number(maximum)}"
    )


def format_duration(seconds) -> str:

    if not is_available(seconds):
        return NOT_AVAILABLE

    if seconds < 0:
        return NOT_AVAILABLE

    seconds = int(round(float(seconds)))

    hours, remaining = divmod(seconds, 3600)

    minutes, seconds = divmod(remaining, 60)

    if hours:
        return f"{hours}h {minutes}m"

    if minutes:
        return f"{minutes}m {seconds}s"

    return f"{seconds}s"


def humanize_label(value: str) -> str:

    return str(value).replace("_", " ").title()