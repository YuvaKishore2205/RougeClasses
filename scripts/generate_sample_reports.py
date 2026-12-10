"""Generate reproducible student and teacher sample reports."""

import json

from datetime import datetime, timezone

import pandas as pd

from src.config import (
    SAMPLE_OUTPUTS_DIR,
    STUDENT_REPORTS_DIR,
    BATCH_REPORTS_DIR,
)

from src.data.processed_store import (
    load_processed_attempts,
)

from src.services.intelligence_service import (
    StudentIntelligenceService,
)

from src.services.batch_service import (
    BatchIntelligenceService,
)

from src.services.student_export import (
    export_student_json,
    export_student_markdown,
)

from src.services.batch_export import (
    export_batch_json,
    export_batch_markdown,
)


def write_text(path, content):

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        content,
        encoding="utf-8",
    )

    print(f"Generated: {path.name}")


def select_sample_student(dataframe, track):

    students = sorted(
        dataframe.loc[
            dataframe["exam_track"].eq(track),
            "student_id",
        ].unique().tolist()
    )

    if not students:

        raise ValueError(
            f"No students found for {track}."
        )

    # Deterministic selection, not based on performance.
    return students[0]


def generate_student_reports(dataframe):

    service = StudentIntelligenceService(
        dataframe
    )

    manifest = []

    for track in ("JEE", "NEET"):

        student_id = select_sample_student(
            dataframe,
            track,
        )

        print(
            f"\nGenerating {track} student: "
            f"{student_id}"
        )

        report = service.generate_report(
            student_id,
            through_test_number=5,
        )

        directory = (
            STUDENT_REPORTS_DIR
            / track.lower()
        )

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        write_text(
            directory / "student_report.json",
            export_student_json(report),
        )

        write_text(
            directory / "student_report.md",
            export_student_markdown(report),
        )

        performance = report.performance

        performance.assessment_history.to_csv(
            directory / "assessment_history.csv",
            index=False,
        )

        for level, breakdown in (
            performance.academic_breakdown.items()
        ):

            breakdown.to_csv(
                directory / f"{level}_performance.csv",
                index=False,
            )

        performance.error_dna[
            "distribution"
        ].to_csv(
            directory / "error_dna_distribution.csv",
            index=False,
        )

        performance.time_confidence[
            "distribution"
        ].to_csv(
            directory / "time_confidence.csv",
            index=False,
        )

        report.learning_priorities.to_csv(
            directory / "learning_priorities.csv",
            index=False,
        )

        pd.DataFrame([
            recommendation.to_dict()
            for recommendation
            in report.recommendations
        ]).to_csv(
            directory / "recommendations.csv",
            index=False,
        )

        pd.DataFrame(
            report.study_plan.to_dict()["sessions"]
        ).to_csv(
            directory / "study_plan.csv",
            index=False,
        )

        report.readiness["history"].to_csv(
            directory / "readiness_history.csv",
            index=False,
        )

        manifest.append({
            "exam_track": track,
            "student_id": student_id,
            "through_test_number": (
                report.through_test_number
            ),
            "question_records": (
                performance.overall_performance
                .total_questions
            ),
            "recommendation_count": len(
                report.recommendations
            ),
            "directory": str(
                directory.relative_to(
                    SAMPLE_OUTPUTS_DIR
                )
            ),
        })

    return manifest


def generate_batch_reports(dataframe):

    service = BatchIntelligenceService(
        dataframe
    )

    manifest = []

    for track in ("JEE", "NEET"):

        for batch in service.list_batches(track):

            print(f"\nGenerating batch: {batch}")

            report = service.generate_report(
                exam_track=track,
                batch_id=batch,
                through_test_number=5,
            )

            directory = (
                BATCH_REPORTS_DIR / batch.lower()
            )

            directory.mkdir(
                parents=True,
                exist_ok=True,
            )

            write_text(
                directory / "teacher_report.json",
                export_batch_json(report),
            )

            write_text(
                directory / "teacher_report.md",
                export_batch_markdown(report),
            )

            tables = {
                "student_comparison": (
                    report.student_comparison
                ),
                "assessment_history": (
                    report.assessment_history
                ),
                "chapter_performance": (
                    report.chapter_performance
                ),
                "miss_rate_heatmap": (
                    report.miss_rate_heatmap
                    .reset_index()
                ),
                "accuracy_heatmap": (
                    report.accuracy_heatmap
                    .reset_index()
                ),
                "reteaching_priorities": (
                    report.reteaching_priorities
                ),
                "faculty_attention": (
                    report.faculty_attention
                ),
                "error_dna_distribution": (
                    report.error_dna["distribution"]
                ),
                "time_confidence": (
                    report.time_confidence[
                        "distribution"
                    ]
                ),
            }

            for name, table in tables.items():

                table.to_csv(
                    directory / f"{name}.csv",
                    index=False,
                )

            manifest.append({
                "exam_track": track,
                "batch_id": batch,
                "students": (
                    report.summary["students_count"]
                ),
                "question_records": (
                    report.summary["total_questions"]
                ),
                "faculty_review_students": (
                    report.summary[
                        "faculty_review_students"
                    ]
                ),
                "reteaching_chapters": (
                    report.summary[
                        "reteaching_chapters"
                    ]
                ),
                "directory": str(
                    directory.relative_to(
                        SAMPLE_OUTPUTS_DIR
                    )
                ),
            })

    return manifest


def main():

    dataframe = load_processed_attempts()

    students = generate_student_reports(
        dataframe
    )

    batches = generate_batch_reports(
        dataframe
    )

    manifest = {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "dataset_type": "synthetic",
        "student_selection_method": (
            "First student ID in sorted order "
            "within each exam track."
        ),
        "student_reports": students,
        "batch_reports": batches,
        "summary": {
            "student_reports": len(students),
            "batch_reports": len(batches),
            "batch_students_covered": sum(
                batch["students"]
                for batch in batches
            ),
            "batch_question_records": sum(
                batch["question_records"]
                for batch in batches
            ),
        },
    }

    write_text(
        SAMPLE_OUTPUTS_DIR / "manifest.json",
        json.dumps(manifest, indent=2),
    )

    print("\nSAMPLE REPORT GENERATION COMPLETE")

    print(
        json.dumps(
            manifest["summary"],
            indent=2,
        )
    )


if __name__ == "__main__":

    main()