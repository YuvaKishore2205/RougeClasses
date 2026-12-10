
"""Inspect final Error DNA classifications."""

from time import perf_counter

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_dna import (
    ErrorDNAEngine,
)


def main() -> int:

    started = perf_counter()

    dataframe = load_processed_attempts()

    engine = ErrorDNAEngine()

    classified = engine.classify(dataframe)

    print("ERROR DNA ENGINE")

    print("Version:", engine.version)

    print("Input shape:", dataframe.shape)

    print("Output shape:", classified.shape)

    print("\nCLASSIFICATION DISTRIBUTION")

    print(
        classified["error_category"]
        .value_counts()
        .to_string()
    )

    print("\nCONFIDENCE DISTRIBUTION")

    print(
        classified["error_confidence_level"]
        .value_counts()
        .to_string()
    )

    print("\nEVIDENCE STATUS")

    print(
        classified["error_evidence_status"]
        .value_counts()
        .to_string()
    )

    errors = classified.loc[
        classified["evidence_is_error"]
    ]

    supported = errors.loc[
        errors["error_evidence_status"].eq(
            "supported_hypothesis"
        )
    ]

    coverage = (
        100 * len(supported) / len(errors)
        if len(errors)
        else 0
    )

    print("\nError records:", len(errors))

    print("Supported hypotheses:", len(supported))

    print("Classification coverage:", round(coverage, 2))

    print("\nEXAMPLE CLASSIFICATIONS")

    for category, group in supported.groupby(
        "error_category"
    ):

        row = group.iloc[0]

        print("\nCategory:", category)

        print("Attempt:", row["attempt_uid"])

        print("Score:", row["error_confidence_score"])

        print("Explanation:", row["error_explanation"])

    assert len(classified) == len(dataframe)

    assert classified["attempt_uid"].is_unique

    print(
        "\nDuration:",
        round(perf_counter() - started, 2),
        "seconds",
    )

    print("ERROR DNA VERIFICATION PASSED")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
