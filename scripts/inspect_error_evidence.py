
"""Inspect extracted Error DNA evidence."""

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_evidence import (
    EVIDENCE_COLUMNS,
    extract_error_evidence,
    summarize_evidence,
)


def main() -> int:

    dataframe = load_processed_attempts()

    evidence = extract_error_evidence(
        dataframe
    )

    print("ERROR DNA EVIDENCE EXTRACTION")

    print("Original shape:", dataframe.shape)

    print("Enriched shape:", evidence.shape)

    print("New evidence features:", len(EVIDENCE_COLUMNS))

    print("\nOVERALL EVIDENCE DISTRIBUTION")

    print(
        summarize_evidence(evidence)
        .round(2)
        .to_string(index=False)
    )

    errors = evidence.loc[
        evidence["evidence_is_error"]
    ]

    print("\nERROR RECORDS:", len(errors))

    print("\nEVIDENCE AMONG ERROR RECORDS")

    print(
        summarize_evidence(errors)
        .round(2)
        .to_string(index=False)
    )

    print("\nHISTORICAL EVIDENCE BY ASSESSMENT")

    print(
        evidence.groupby("test_number")[
            "evidence_history_sufficient"
        ].mean().mul(100).round(2)
    )

    assert len(evidence) == len(dataframe)

    assert evidence["attempt_uid"].is_unique

    assert not evidence.loc[
        evidence["test_number"].eq(1),
        "evidence_history_sufficient",
    ].any()

    print("\nEVIDENCE VERIFICATION PASSED")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
