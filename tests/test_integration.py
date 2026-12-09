
"""End-to-end data pipeline integration tests."""

import pytest

from src.data.quality_report import (
    build_quality_report,
    capture_fingerprints,
    check_report_freshness,
    load_json_report,
    save_json_report,
    save_markdown_report,
)


pytestmark = [
    pytest.mark.integration,
    pytest.mark.dataset,
]


@pytest.fixture
def quality_report(
    datasets,
    temporary_raw_data,
):
    fingerprints = capture_fingerprints(
        temporary_raw_data
    )

    return build_quality_report(
        datasets=datasets,
        raw_data_dir=temporary_raw_data,
        expected_fingerprints=fingerprints,
    )


def test_complete_quality_pipeline(
    quality_report,
):
    scope = quality_report[
        "analytical_scope"
    ]

    assert scope["can_proceed"]

    assert scope["status"] == (
        "PROCEED_WITH_LIMITATIONS"
    )

    assert not quality_report[
        "analytics_blockers"
    ]


def test_report_preserves_record_counts(
    quality_report,
):
    expected = {
        "students": 50,
        "tests": 250,
        "questions": 360,
        "attempts": 22500,
    }

    for name, count in expected.items():

        assert quality_report[
            "datasets"
        ][name]["dataframe"]["rows"] == count


def test_report_contains_identifier_limitations(
    quality_report,
):
    limitations = quality_report[
        "analytical_scope"
    ]["limitations"]

    codes = {
        item["code"]
        for item in limitations
    }

    assert "unreliable_question_identity" in codes

    assert "unreliable_attempt_identity" in codes


def test_report_contains_verified_timing(
    quality_report,
):
    references = quality_report[
        "verified_references"
    ]

    assert references[
        "expected_time_seconds_by_difficulty"
    ] == {
        "easy": 45,
        "medium": 75,
        "hard": 110,
    }


def test_report_json_and_markdown_exports(
    quality_report,
    tmp_path,
):
    json_path = tmp_path / "quality.json"

    markdown_path = tmp_path / "quality.md"

    save_json_report(
        quality_report,
        json_path,
    )

    save_markdown_report(
        quality_report,
        markdown_path,
    )

    loaded = load_json_report(json_path)

    assert loaded == quality_report

    markdown = markdown_path.read_text(
        encoding="utf-8"
    )

    assert "PROCEED_WITH_LIMITATIONS" in markdown

    assert "Identifier Integrity" in markdown


def test_report_freshness_after_generation(
    quality_report,
    temporary_raw_data,
):
    result = check_report_freshness(
        quality_report,
        temporary_raw_data,
    )

    assert result["is_current"]


def test_source_change_during_generation_rejected(
    datasets,
    temporary_raw_data,
):
    fingerprints = capture_fingerprints(
        temporary_raw_data
    )

    path = temporary_raw_data / "attempts.csv"

    with path.open(
        "a",
        encoding="utf-8",
    ) as file:

        file.write("\n")

    with pytest.raises(
        RuntimeError,
        match="Source files changed",
    ):

        build_quality_report(
            datasets=datasets,
            raw_data_dir=temporary_raw_data,
            expected_fingerprints=fingerprints,
        )


def test_blocked_data_has_no_supported_operations(
    datasets,
    temporary_raw_data,
):
    fingerprints = capture_fingerprints(
        temporary_raw_data
    )

    frame = datasets.attempts

    frame.loc[
        frame.index[0],
        "marks_awarded",
    ] = 999

    report = build_quality_report(
        datasets=datasets,
        raw_data_dir=temporary_raw_data,
        expected_fingerprints=fingerprints,
    )

    scope = report["analytical_scope"]

    assert not scope["can_proceed"]

    assert scope["supported_operations"] == []
