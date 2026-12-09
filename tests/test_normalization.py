
"""Unit tests for assessment normalization."""

import pandas as pd
import pytest

from src.data.normalization import (
    normalize_boolean,
    normalize_category,
    normalize_date,
    normalize_identifier,
    normalize_integer,
    normalize_numeric,
    normalize_option,
    normalize_string,
)
from src.data.preprocessing_models import (
    PreprocessingError,
)


@pytest.mark.unit
def test_normalize_string():

    series = pd.Series([
        " Physics ",
        " Chemistry ",
    ])

    result = normalize_string(series)

    assert result.tolist() == [
        "Physics",
        "Chemistry",
    ]

    assert str(result.dtype) == "string"


@pytest.mark.unit
def test_nullable_string():

    series = pd.Series([
        "A",
        None,
        "",
    ])

    result = normalize_string(
        series,
        nullable=True,
    )

    assert result.isna().sum() == 2


@pytest.mark.unit
def test_required_string_rejects_missing():

    with pytest.raises(PreprocessingError):

        normalize_string(
            pd.Series(["Physics", None])
        )


@pytest.mark.unit
def test_identifier_preservation():

    series = pd.Series([
        "Q0001",
        "Q0001",
        "Q0002",
    ])

    result = normalize_identifier(series)

    assert result.tolist() == series.tolist()

    assert len(result) == 3


@pytest.mark.unit
def test_identifier_rejects_blank():

    with pytest.raises(PreprocessingError):

        normalize_identifier(
            pd.Series(["S001", " "])
        )


@pytest.mark.unit
def test_normalize_category():

    result = normalize_category(
        pd.Series([
            "jee",
            " NEET ",
            "JEE",
        ]),
        ("JEE", "NEET"),
    )

    assert result.tolist() == [
        "JEE",
        "NEET",
        "JEE",
    ]


@pytest.mark.unit
def test_invalid_category():

    with pytest.raises(PreprocessingError):

        normalize_category(
            pd.Series(["UNKNOWN"]),
            ("JEE", "NEET"),
        )


@pytest.mark.unit
def test_normalize_numeric():

    result = normalize_numeric(
        pd.Series(["45", "75.5", 110])
    )

    assert result.tolist() == [
        45.0,
        75.5,
        110.0,
    ]

    assert str(result.dtype) == "Float64"


@pytest.mark.unit
def test_invalid_numeric():

    with pytest.raises(PreprocessingError):

        normalize_numeric(
            pd.Series(["45", "invalid"])
        )


@pytest.mark.unit
def test_non_finite_numeric():

    with pytest.raises(PreprocessingError):

        normalize_numeric(
            pd.Series([45, float("inf")])
        )


@pytest.mark.unit
def test_normalize_integer():

    result = normalize_integer(
        pd.Series(["1", "2", "3"])
    )

    assert result.tolist() == [1, 2, 3]

    assert str(result.dtype) == "Int64"


@pytest.mark.unit
def test_fractional_integer_rejected():

    with pytest.raises(PreprocessingError):

        normalize_integer(
            pd.Series([1, 2.5, 3])
        )


@pytest.mark.unit
def test_normalize_boolean():

    result = normalize_boolean(
        pd.Series([
            "True",
            "False",
            "1",
            "0",
            True,
            False,
        ])
    )

    assert result.tolist() == [
        True,
        False,
        True,
        False,
        True,
        False,
    ]

    assert str(result.dtype) == "boolean"


@pytest.mark.unit
def test_invalid_boolean():

    with pytest.raises(PreprocessingError):

        normalize_boolean(
            pd.Series(["unknown"])
        )


@pytest.mark.unit
def test_nullable_boolean():

    result = normalize_boolean(
        pd.Series(["True", None]),
        nullable=True,
    )

    assert result.iloc[0]

    assert pd.isna(result.iloc[1])


@pytest.mark.unit
def test_normalize_date():

    result = normalize_date(
        pd.Series([
            "2026-10-05",
            "2026-11-02",
        ])
    )

    assert str(result.dtype) == "datetime64[ns]"

    assert result.iloc[0] == pd.Timestamp(
        "2026-10-05"
    )


@pytest.mark.unit
def test_invalid_date():

    with pytest.raises(PreprocessingError):

        normalize_date(
            pd.Series(["2026-02-30"])
        )


@pytest.mark.unit
def test_normalize_options():

    result = normalize_option(
        pd.Series(["a", " B ", "c", "D"])
    )

    assert result.tolist() == [
        "A",
        "B",
        "C",
        "D",
    ]


@pytest.mark.unit
def test_nullable_options():

    result = normalize_option(
        pd.Series(["A", None]),
        nullable=True,
    )

    assert result.isna().sum() == 1


@pytest.mark.unit
def test_invalid_option():

    with pytest.raises(PreprocessingError):

        normalize_option(
            pd.Series(["E"])
        )


@pytest.mark.unit
def test_normalization_does_not_mutate_input():

    original = pd.Series([
        " Physics ",
        " Chemistry ",
    ])

    before = original.copy(deep=True)

    normalize_string(original)

    pd.testing.assert_series_equal(
        original,
        before,
    )
