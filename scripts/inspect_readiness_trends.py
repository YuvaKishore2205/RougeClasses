
"""Inspect student readiness trends."""

from src.data.processed_store import load_processed_attempts

from src.intelligence.readiness_trends import (
    student_readiness_analysis,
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

        result = student_readiness_analysis(
            dataframe,
            student_id,
        )

        print("\n" + "=" * 60)
        print(track, student_id)

        print("\nREADINESS HISTORY")

        print(
            result["history"][
                [
                    "test_number",
                    "readiness_score",
                    "readiness_band",
                    "assessments_used",
                ]
            ].to_string(index=False)
        )

        print("\nTREND")
        print(result["trend"])

        print("\nCONTRIBUTING FACTORS")

        print(
            result["factors"][
                [
                    "component",
                    "contribution",
                    "maximum_contribution",
                    "contribution_gap",
                ]
            ].round(2).to_string(index=False)
        )

        print("\nCOMPONENT CHANGES")

        print(
            result["component_changes"]
            .round(2).to_string(index=False)
        )

        assert len(result["history"]) == 5

        assert result["trend"]["available_scores"] == 4

        assert (
            result["current"].readiness_score
            == result["trend"]["latest_score"]
        )

    print("\nREADINESS TREND VERIFICATION PASSED")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
