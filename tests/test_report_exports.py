"""Report serialization and export tests."""

import json

from dataclasses import dataclass

import numpy as np
import pandas as pd
import pytest

from src.services.report_serializer import (
    serialize_json,
    to_serializable,
    markdown_table,
)

from src.services.batch_service import (
    BatchIntelligenceService,
)

from src.services.batch_export import (
    export_batch_json,
    export_batch_markdown,
)


@dataclass
class SampleReport:

    score: int
    accuracy: float


def test_dataclass_serialization():

    result = to_serializable(
        SampleReport(100, 75.0)
    )

    assert result == {
        "score": 100,
        "accuracy": 75.0,
    }


@pytest.mark.parametrize(
    "value",
    [
        None,
        pd.NA,
        pd.NaT,
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_missing_values(value):

    assert to_serializable(value) is None


def test_numpy_serialization():

    result = to_serializable({
        "count": np.int64(10),
        "accuracy": np.float64(80.0),
        "valid": np.bool_(True),
    })

    assert result == {
        "count": 10,
        "accuracy": 80.0,
        "valid": True,
    }


def test_dataframe_serialization():

    dataframe = pd.DataFrame({
        "student": ["S1", "S2"],
        "accuracy": [80.0, None],
    })

    result = to_serializable(dataframe)

    assert result[0]["accuracy"] == 80.0

    assert result[1]["accuracy"] is None


def test_strict_json():

    result = serialize_json({
        "score": float("nan"),
        "accuracy": 70.0,
    })

    parsed = json.loads(result)

    assert parsed["score"] is None

    assert parsed["accuracy"] == 70.0


def test_markdown_table():

    dataframe = pd.DataFrame({
        "subject": ["Physics"],
        "accuracy": [80.0],
    })

    result = markdown_table(dataframe)

    assert "| Subject | Accuracy |" in result

    assert "| Physics | 80.00 |" in result


def test_empty_markdown_table():

    result = markdown_table(pd.DataFrame())

    assert "No eligible records" in result


def test_markdown_escaping():

    dataframe = pd.DataFrame({
        "label": ["Physics | Motion"],
    })

    result = markdown_table(dataframe)

    assert "Physics \\| Motion" in result


def test_unsupported_type():

    with pytest.raises(TypeError):

        to_serializable(object())


@pytest.fixture(scope="module")
def batch_report():

    service = BatchIntelligenceService()

    return service.generate_report(
        "JEE",
        "JEE-2027-A",
        5,
    )


def test_batch_json_export(batch_report):

    payload = json.loads(
        export_batch_json(batch_report)
    )

    assert payload["exam_track"] == "JEE"

    assert payload["batch_id"] == "JEE-2027-A"

    assert payload["summary"]["total_questions"] == 5850


def test_batch_markdown_export(batch_report):

    result = export_batch_markdown(batch_report)

    assert "Teacher Intelligence Report" in result

    assert "Reteaching Priorities" in result

    assert "Limitations and Next Data Needed" in result


def test_heatmap_identity_preserved(batch_report):

    payload = json.loads(
        export_batch_json(batch_report)
    )

    assert "student_id" in payload[
        "miss_rate_heatmap"
    ][0]