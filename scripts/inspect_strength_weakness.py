
"""Inspect evidence-backed academic diagnostics."""

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.strength_weakness import (
    student_strength_weakness_analysis,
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

        result = student_strength_weakness_analysis(
            dataframe,
            student_id,
        )

        print("\n" + "=" * 80)

        print(
            f"{track} ACADEMIC DIAGNOSTICS | {student_id}"
        )

        for level, analysis in result["levels"].items():

            print(f"\n{level.upper()}")

            print("Classification summary:")

            print(analysis["summary"])

            for category in (
                "strengths",
                "weaknesses",
                "attention_areas",
            ):

                print(f"\n{category.upper()}")

                records = analysis[category]

                if records.empty:

                    print("No eligible groups.")

                    continue

                for _, row in records.iterrows():

                    names = [
                        str(row[column])
                        for column in (
                            "subject",
                            "chapter",
                            "topic",
                            "difficulty",
                        )
                        if column in row.index
                    ]

                    print("\n" + " > ".join(names))

                    print(
                        "Classification:",
                        row["classification"],
                    )

                    print(
                        "Evidence:",
                        row["evidence_summary"],
                    )

                    print(
                        "Reason:",
                        row["diagnostic_reason"],
                    )

                    print(
                        "Priority:",
                        row["priority_score"],
                    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
