import pandas as pd
import pytest

from src.ui.formatters import (
    format_number,
    format_percentage,
    format_score,
    format_duration,
    humanize_label,
)


@pytest.mark.parametrize(
    "value",
    [None, float("nan"), float("inf"), pd.NA],
)
def test_missing_values(value):

    assert format_number(value) == "—"

    assert format_percentage(value) == "—"


def test_number_format():

    assert format_number(22500) == "22,500"


def test_decimal_format():

    assert format_number(12.345, 2) == "12.35"


def test_percentage():

    assert format_percentage(67.25) == "67.2%"


def test_zero_percentage():

    assert format_percentage(0) == "0.0%"


def test_negative_score():

    assert format_score(-20, 360) == "-20 / 360"


def test_missing_score():

    assert format_score(None, 360) == "—"


@pytest.mark.parametrize(
    "seconds,expected",
    [
        (45, "45s"),
        (90, "1m 30s"),
        (3600, "1h 0m"),
        (3660, "1h 1m"),
        (-10, "—"),
    ],
)
def test_duration(seconds, expected):

    assert format_duration(seconds) == expected


def test_humanize_label():

    assert humanize_label("fast_correct") == "Fast Correct"