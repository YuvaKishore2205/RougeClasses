
"""Inspect and document preprocessing feature contracts."""

from collections import Counter

from src.config import DOCS_DIR
from src.data.preprocessing_config import (
    DEFAULT_PREPROCESSING_CONFIG,
    FEATURE_SCHEMA_VERSION,
)
from src.data.preprocessing_contracts import (
    ENRICHED_ATTEMPT_COLUMNS,
    RAW_ATTEMPT_COLUMNS,
)
from src.features.feature_registry import (
    FEATURES,
    get_historical_features,
)


def generate_feature_dictionary() -> None:
    """Generate Markdown documentation from the registry."""

    destination = (
        DOCS_DIR / "FEATURE_DICTIONARY.md"
    )

    lines = [
        "# RougeClasses — Feature Dictionary",
        "",
        f"Feature schema version: {FEATURE_SCHEMA_VERSION}",
        "",
        "## Overview",
        "",
        f"- Original columns: {len(RAW_ATTEMPT_COLUMNS)}",
        f"- Engineered columns: {len(FEATURES)}",
        f"- Total planned columns: "
        f"{len(ENRICHED_ATTEMPT_COLUMNS)}",
        "",
        "The feature registry defines the planned "
        "intelligence-ready dataset contract.",
        "",
        "## Engineered Features",
        "",
        "| Feature | Group | Data type | Nullable | "
        "Historical | Description |",
        "|---|---|---|---|---|---|",
    ]

    for feature in FEATURES:

        lines.append(
            f"| `{feature.name}` "
            f"| {feature.group} "
            f"| {feature.dtype} "
            f"| {'Yes' if feature.nullable else 'No'} "
            f"| {'Yes' if feature.historical else 'No'} "
            f"| {feature.description} |"
        )

    lines.extend([
        "",
        "## Historical Feature Policy",
        "",
        "Historical features must use previous tests only.",
        "",
        "Current-test and future-test responses must not "
        "enter prior-history calculations.",
        "",
        "Historical accuracy is undefined when the "
        "previous attempted-question count is zero.",
        "",
        "Accuracy features use fractions between zero and "
        "one rather than percentages.",
        "",
        "## Timing Policy",
        "",
        "Expected times come from verified difficulty "
        "references.",
        "",
        "Timing ratios are behavioural proxies, not "
        "direct confidence measurements.",
        "",
        "Skipped responses do not receive fast or slow "
        "attempt classifications.",
        "",
        "## Identity Policy",
        "",
        "Original attempt and question identifiers are "
        "preserved for traceability.",
        "",
        "The internal attempt identity is derived from "
        "the validated test ID and question order.",
        "",
        "Direct question-ID joins are prohibited for "
        "the supplied dataset.",
        "",
        "## Evidence Limitations",
        "",
        "Evidence thresholds are configurable heuristics.",
        "",
        "Feature values do not establish psychological "
        "states or confirmed learning diagnoses.",
        "",
        "## Implementation Status",
        "",
        "This document describes the feature contract. "
        "Feature calculation is implemented in subsequent "
        "preprocessing stages.",
        "",
    ])

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print("Feature dictionary:", destination)


def main():

    print("=" * 60)

    print("ROUGECLASSES FEATURE CONTRACT")

    print("=" * 60)

    print(
        "Feature schema version:",
        FEATURE_SCHEMA_VERSION,
    )

    print(
        "Original attempt columns:",
        len(RAW_ATTEMPT_COLUMNS),
    )

    print(
        "Engineered features:",
        len(FEATURES),
    )

    print(
        "Total planned columns:",
        len(ENRICHED_ATTEMPT_COLUMNS),
    )

    print(
        "Historical features:",
        len(get_historical_features()),
    )

    print("\nFEATURE GROUPS")

    counts = Counter(
        feature.group
        for feature in FEATURES
    )

    for group, count in counts.items():

        print(f"{group:15} {count:3}")

    print("\nPREPROCESSING CONFIGURATION")

    print(DEFAULT_PREPROCESSING_CONFIG)

    print("\nFEATURE DEFINITIONS")

    for feature in FEATURES:

        print(
            f"{feature.name:35} "
            f"{feature.dtype:10} "
            f"nullable={feature.nullable}"
        )

    generate_feature_dictionary()

    print("\nFeature contract inspection completed.")


if __name__ == "__main__":

    main()
