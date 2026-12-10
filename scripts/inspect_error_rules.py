
"""Inspect independent Error DNA hypotheses."""

from collections import Counter

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_evidence import (
    extract_error_evidence,
)

from src.intelligence.error_rules import (
    evaluate_error_hypotheses,
    rank_hypotheses,
)


def main() -> int:

    dataframe = load_processed_attempts()

    evidence = extract_error_evidence(dataframe)

    errors = evidence.loc[
        evidence["evidence_is_error"]
    ]

    eligible_counts = Counter()

    examples = {}

    no_eligible_hypothesis = 0

    competing_hypotheses = 0

    for _, row in errors.iterrows():

        hypotheses = evaluate_error_hypotheses(
            row
        )

        ranked = rank_hypotheses(hypotheses)

        if not ranked:

            no_eligible_hypothesis += 1

            continue

        if len(ranked) > 1:

            competing_hypotheses += 1

        for hypothesis in ranked:

            eligible_counts[hypothesis.category] += 1

            if hypothesis.category not in examples:

                examples[hypothesis.category] = (
                    row["attempt_uid"],
                    hypothesis,
                )

    print("ERROR DNA HYPOTHESIS ANALYSIS")

    print("Error records:", len(errors))

    print("\nELIGIBLE HYPOTHESES")

    for category, count in sorted(
        eligible_counts.items()
    ):

        print(f"{category}: {count}")

    print(
        "\nNo eligible hypothesis:",
        no_eligible_hypothesis,
    )

    print(
        "Competing hypotheses:",
        competing_hypotheses,
    )

    print("\nEXAMPLE HYPOTHESES")

    for category, example in examples.items():

        attempt_uid, hypothesis = example

        print("\nCategory:", category)

        print("Attempt:", attempt_uid)

        print("Score:", hypothesis.score)

        print("Explanation:", hypothesis.explanation)

        for signal in hypothesis.signals:

            print(
                f"  {signal.name}: "
                f"{signal.observed_value} | "
                f"supported={signal.supported} | "
                f"weight={signal.weight}"
            )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
