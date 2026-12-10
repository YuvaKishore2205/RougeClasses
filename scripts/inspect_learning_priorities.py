"""Inspect learning priorities for both exam tracks."""

from src.data.processed_store import load_processed_attempts
from src.intelligence.learning_priorities import (
    student_learning_priorities,
)


def main():

    dataframe = load_processed_attempts()

    for track in ("JEE", "NEET"):

        student_id = dataframe.loc[
            dataframe["exam_track"].eq(track),
            "student_id",
        ].iloc[0]

        result = student_learning_priorities(
            dataframe,
            student_id,
        )

        print(f"\n{track} STUDENT: {student_id}")

        print("Eligible topics:", result["eligible_topics"])

        print(
            result["priorities"][
                [
                    "priority_rank",
                    "subject",
                    "chapter",
                    "topic",
                    "miss_rate",
                    "marks_lost",
                    "recurrence_rate",
                    "priority_score",
                ]
            ].round(2).to_string(index=False)
        )

        assert len(result["priorities"]) <= 3

        assert result["priorities"][
            "priority_score"
        ].between(0, 100).all()

    print("\nLEARNING PRIORITY VERIFICATION PASSED")


if __name__ == "__main__":
    main()