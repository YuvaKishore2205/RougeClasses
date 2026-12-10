"""Inspect generated student recommendations."""

import json

from src.data.processed_store import load_processed_attempts

from src.intelligence.recommendations import (
    generate_student_recommendations,
)


def main():

    dataframe = load_processed_attempts()

    for track in ("JEE", "NEET"):

        student_id = dataframe.loc[
            dataframe["exam_track"].eq(track),
            "student_id",
        ].iloc[0]

        result = generate_student_recommendations(
            dataframe,
            student_id,
        )

        print(f"\n{track} STUDENT: {student_id}")

        for recommendation in result["recommendations"]:

            print(
                json.dumps(
                    recommendation.to_dict(),
                    indent=2,
                    allow_nan=False,
                )
            )

        assert result["recommendation_count"] <= 3

    print("\nRECOMMENDATION VERIFICATION PASSED")


if __name__ == "__main__":
    main()