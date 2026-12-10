"""Inspect teacher intelligence reports."""

from src.services.batch_service import (
    BatchIntelligenceService,
)


def main():

    service = BatchIntelligenceService()

    for track in ("JEE", "NEET"):

        for batch in service.list_batches(track):

            report = service.generate_report(
                exam_track=track,
                batch_id=batch,
                through_test_number=5,
            )

            print("\n" + "=" * 60)
            print(f"{track} | {batch}")
            print("=" * 60)

            summary = report.summary

            for key in [
                "students_count",
                "tests_count",
                "total_questions",
                "accuracy",
                "miss_rate",
                "faculty_review_students",
                "reteaching_chapters",
            ]:

                print(f"{key}: {summary[key]}")

            print("\nRETEACHING PRIORITIES")

            print(
                report.reteaching_priorities[
                    [
                        "subject",
                        "chapter",
                        "miss_rate",
                        "affected_students",
                        "priority_score",
                    ]
                ].to_string(index=False)
            )

            print("\nFACULTY ATTENTION")

            flagged = report.faculty_attention.loc[
                report.faculty_attention[
                    "attention_status"
                ].eq("faculty_review")
            ]

            print(
                flagged[
                    [
                        "student_id",
                        "student_name",
                        "attention_reason",
                    ]
                ].to_string(index=False)
            )


if __name__ == "__main__":
    main()