
"""Tests for Data Quality service orchestration."""

import pytest

from src.data.quality_report import (
    REPORT_SCHEMA_VERSION,
    capture_fingerprints,
    save_json_report,
)
from src.services.data_quality_service import (
    DataQualityService,
)


@pytest.fixture
def service_environment(tmp_path):

    raw_directory = tmp_path / "raw"

    raw_directory.mkdir()

    for name in [
        "students",
        "tests",
        "questions",
        "attempts",
    ]:

        (raw_directory / f"{name}.csv").write_text(
            "id,value\n1,100\n",
            encoding="utf-8",
        )

    service = DataQualityService(
        raw_data_dir=raw_directory,
        json_report_path=tmp_path / "report.json",
        markdown_report_path=tmp_path / "report.md",
    )

    return service


@pytest.fixture
def valid_report(service_environment):

    fingerprints = capture_fingerprints(
        service_environment.raw_data_dir
    )

    return {
        "report_schema_version": REPORT_SCHEMA_VERSION,
        "datasets": {
            name: {
                "file": {
                    "sha256": fingerprint,
                },
            }
            for name, fingerprint in fingerprints.items()
        },
        "analytical_scope": {
            "can_proceed": True,
            "status": "PROCEED_WITH_LIMITATIONS",
        },
    }


@pytest.mark.unit
def test_missing_report(service_environment):

    assert not service_environment.report_exists()

    assert service_environment.get_report() is None

    eligibility = (
        service_environment
        .get_analytics_eligibility()
    )

    assert not eligibility["can_proceed"]

    assert eligibility["status"] == "REPORT_MISSING"


@pytest.mark.unit
def test_current_report_permits_analytics(
    service_environment,
    valid_report,
):

    save_json_report(
        valid_report,
        service_environment.json_report_path,
    )

    eligibility = (
        service_environment
        .get_analytics_eligibility()
    )

    assert eligibility["can_proceed"]

    assert eligibility["status"] == (
        "PROCEED_WITH_LIMITATIONS"
    )


@pytest.mark.unit
def test_stale_report_blocks_analytics(
    service_environment,
    valid_report,
):

    save_json_report(
        valid_report,
        service_environment.json_report_path,
    )

    path = (
        service_environment.raw_data_dir
        / "attempts.csv"
    )

    path.write_text(
        "id,value\n1,999\n",
        encoding="utf-8",
    )

    eligibility = (
        service_environment
        .get_analytics_eligibility()
    )

    assert not eligibility["can_proceed"]

    assert eligibility["status"] == "REPORT_STALE"


@pytest.mark.unit
def test_blocked_report_prevents_analytics(
    service_environment,
    valid_report,
):

    valid_report["analytical_scope"] = {
        "can_proceed": False,
        "status": "BLOCKED",
    }

    save_json_report(
        valid_report,
        service_environment.json_report_path,
    )

    eligibility = (
        service_environment
        .get_analytics_eligibility()
    )

    assert not eligibility["can_proceed"]

    assert eligibility["status"] == "BLOCKED"


@pytest.mark.unit
def test_corrupted_report_blocks_analytics(
    service_environment,
):

    service_environment.json_report_path.write_text(
        "invalid JSON content",
        encoding="utf-8",
    )

    eligibility = (
        service_environment
        .get_analytics_eligibility()
    )

    assert not eligibility["can_proceed"]

    assert eligibility["status"] == "REPORT_ERROR"


@pytest.mark.integration
@pytest.mark.dataset
def test_service_regenerates_reports(
    temporary_raw_data,
    tmp_path,
):

    service = DataQualityService(
        raw_data_dir=temporary_raw_data,
        json_report_path=tmp_path / "quality.json",
        markdown_report_path=tmp_path / "quality.md",
    )

    report = service.regenerate_report()

    assert service.report_exists()

    assert service.markdown_report_path.is_file()

    assert report["analytical_scope"]["can_proceed"]

    assert service.get_freshness(
        report
    )["is_current"]

    assert service.get_report() == report
