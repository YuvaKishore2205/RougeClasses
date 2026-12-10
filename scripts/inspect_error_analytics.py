
"""Inspect student-level Error DNA analytics."""

import json

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_analytics import (
    student_error_dna_analysis,
)


def main() -> int:

    dataframe = load_processed_attempts()

    for track in ("JEE", "NEET"):

        student_id = sorted(
            dataframe.loc[
                dataframe["exam_track"].eq(track),
                "student_id",
            ].unique()
        )[0]

        result = student_error_dna_analysis(
            dataframe,
            student_id,
        )

        print("\n" + "=" * 70)

        print(track, "STUDENT:", student_id)

        print("\nERROR DNA SUMMARY")

        print(
            json.dumps(
                result["summary"],
                indent=2,
                allow_nan=False,
            )
        )

        print("\nERROR DISTRIBUTION")

        print(
            result["distribution"][
                [
                    "label",
                    "count",
                    "percentage_of_errors",
                    "marks_lost",
                ]
            ].round(2).to_string(index=False)
        )

        print("\nTOP ERROR HOTSPOTS")

        print(
            result["hotspots"]
            .round(2)
            .to_string(index=False)
        )

        print("\nERROR PATTERNS BY ASSESSMENT")

        print(
            result["by_test"][
                [
                    "test_number",
                    "total_errors",
                    "classified_errors",
                    "classification_coverage",
                    "insufficient_evidence",
                ]
            ].round(2).to_string(index=False)
        )

        print("\nSUPPORTING EVIDENCE")

        for _, row in result[
            "evidence_examples"
        ].iterrows():

            print("\n", row["error_category"])

            print(row["error_explanation"])

        assert result["summary"]["total_questions"] == 450

        assert (
            result["distribution"]["count"].sum()
            == result["summary"]["total_errors"]
        )

    print("\nERROR ANALYTICS VERIFICATION PASSED")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
