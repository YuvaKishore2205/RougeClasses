"""Inspect personalized 48-hour study plans."""

import pandas as pd

from src.data.processed_store import load_processed_attempts

from src.intelligence.study_planner import (
    generate_student_study_plan,
)


def main():

    dataframe = load_processed_attempts()

    for track in ("JEE", "NEET"):

        student_id = dataframe.loc[
            dataframe["exam_track"].eq(track),
            "student_id",
        ].iloc[0]

        plan = generate_student_study_plan(
            dataframe,
            student_id,
        )

        print(f"\n{track} STUDENT: {student_id}")
        print("Status:", plan.status)
        print("Study minutes:", plan.total_study_minutes)
        print("Break minutes:", plan.total_break_minutes)

        sessions = pd.DataFrame(
            plan.to_dict()["sessions"]
        )

        if not sessions.empty:

            print(
                sessions[
                    [
                        "day",
                        "session_number",
                        "subject",
                        "topic",
                        "activity_type",
                        "duration_minutes",
                    ]
                ].to_string(index=False)
            )

            assert plan.total_study_minutes == 360

            assert sessions.groupby("day")[
                "duration_minutes"
            ].sum().eq(180).all()

            assert sessions["duration_minutes"].le(45).all()

        print("\nLEARNING OBJECTIVES")

        for objective in plan.objectives:
            print("-", objective)

    print("\nSTUDY PLAN VERIFICATION PASSED")


if __name__ == "__main__":
    main()