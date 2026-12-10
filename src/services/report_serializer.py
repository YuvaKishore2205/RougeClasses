"""Shared report serialization utilities."""

import json
import math

from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd


def to_serializable(value):

    if value is None or value is pd.NA or value is pd.NaT:
        return None

    if isinstance(value, pd.DataFrame):

        return to_serializable(
            value.to_dict(orient="records")
        )

    if isinstance(value, pd.Series):

        return to_serializable(value.to_dict())

    if is_dataclass(value):

        return to_serializable(asdict(value))

    if isinstance(value, dict):

        return {
            str(key): to_serializable(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):

        return [
            to_serializable(item)
            for item in value
        ]

    if isinstance(value, np.ndarray):

        return to_serializable(value.tolist())

    if isinstance(value, np.generic):

        return to_serializable(value.item())

    if isinstance(value, (datetime, date)):

        return value.isoformat()

    if isinstance(value, Path):

        return str(value)

    if isinstance(value, float):

        return value if math.isfinite(value) else None

    if isinstance(value, (str, int, bool)):

        return value

    raise TypeError(
        f"Unsupported report value: {type(value).__name__}"
    )


def serialize_json(payload: dict) -> str:

    return json.dumps(
        to_serializable(payload),
        indent=2,
        ensure_ascii=False,
        allow_nan=False,
    )


def dataframe_to_csv(dataframe: pd.DataFrame) -> str:

    return dataframe.to_csv(index=False)


def format_value(value) -> str:

    value = to_serializable(value)

    if value is None:
        return "Unavailable"

    if isinstance(value, float):
        return f"{value:.2f}"

    return str(value)


def format_percent(value) -> str:

    value = to_serializable(value)

    if value is None:
        return "Unavailable"

    return f"{value:.1f}%"


def markdown_table(
    dataframe: pd.DataFrame,
    columns: list[str] | None = None,
) -> str:

    if dataframe.empty:
        return "_No eligible records._"

    if columns is not None:
        dataframe = dataframe[columns]

    def escape(value):

        return (
            format_value(value)
            .replace("|", "\\|")
            .replace("\n", " ")
        )

    headers = [
        column.replace("_", " ").title()
        for column in dataframe.columns
    ]

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(
            ["---"] * len(headers)
        ) + " |",
    ]

    for row in dataframe.itertuples(
        index=False,
        name=None,
    ):

        lines.append(
            "| "
            + " | ".join(escape(value) for value in row)
            + " |"
        )

    return "\n".join(lines)