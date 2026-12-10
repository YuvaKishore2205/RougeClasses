"""Tests for submission deliverables verification."""

from scripts.verify_deliverables import (
    check_file,
    verify_deliverables,
)


def test_missing_file(tmp_path):

    assert check_file(
        tmp_path / "missing.md"
    ) == "MISSING"


def test_empty_file(tmp_path):

    path = tmp_path / "empty.md"

    path.touch()

    assert check_file(path) == "EMPTY"


def test_valid_document(tmp_path):

    path = tmp_path / "README.md"

    path.write_text(
        "# Sample document",
        encoding="utf-8",
    )

    assert check_file(path) == "PASSED"


def test_invalid_json(tmp_path):

    path = tmp_path / "invalid.json"

    path.write_text(
        "invalid json",
        encoding="utf-8",
    )

    assert check_file(path) == "INVALID_JSON"


def test_valid_json(tmp_path):

    path = tmp_path / "valid.json"

    path.write_text(
        '{"status": "PASSED"}',
        encoding="utf-8",
    )

    assert check_file(path) == "PASSED"


def test_incomplete_submission(tmp_path):

    report = verify_deliverables(tmp_path)

    assert report["failed"] > 0

    assert report["status"] == "REVIEW_REQUIRED"

    assert report["total_checks"] == (
        report["passed"] + report["failed"]
    )