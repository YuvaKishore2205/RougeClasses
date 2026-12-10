"""Teacher and batch intelligence report exports."""

from src.services.report_serializer import (
    serialize_json,
    markdown_table,
    format_percent,
)


def build_batch_export(report) -> dict:

    return {
        "report_type": "batch_intelligence",

        "exam_track": report.exam_track,

        "batch_id": report.batch_id,

        "through_test_number": (
            report.through_test_number
        ),

        "generated_at": report.generated_at,

        "summary": report.summary,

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
            report.miss_rate_heatmap.reset_index()
        ),

        "accuracy_heatmap": (
            report.accuracy_heatmap.reset_index()
        ),

        "reteaching_priorities": (
            report.reteaching_priorities
        ),

        "faculty_attention": (
            report.faculty_attention
        ),

        "error_dna": report.error_dna,

        "time_confidence": report.time_confidence,

        "limitations": report.limitations,
    }


def export_batch_json(report) -> str:

    return serialize_json(
        build_batch_export(report)
    )


def export_batch_markdown(report) -> str:

    summary = report.summary

    flagged = report.faculty_attention.loc[
        report.faculty_attention[
            "attention_status"
        ].eq("faculty_review")
    ]

    lines = [
        "# RougeClasses — Teacher Intelligence Report",
        "",
        f"**Exam track:** {report.exam_track}",
        f"**Batch:** {report.batch_id or 'All batches'}",
        f"**Through assessment:** {report.through_test_number}",
        f"**Generated:** {report.generated_at}",
        "",
        "## 1. Batch Performance Summary",
        "",
        f"- Students: {summary['students_count']}",
        f"- Assessment sessions: {summary['tests_count']}",
        f"- Questions: {summary['total_questions']}",
        f"- Accuracy: {format_percent(summary['accuracy'])}",
        f"- Miss rate: {format_percent(summary['miss_rate'])}",
        f"- Faculty review: {summary['faculty_review_students']}",
        f"- Reteaching chapters: {summary['reteaching_chapters']}",
        "",
        "## 2. Student Comparison",
        "",
        markdown_table(
            report.student_comparison,
            [
                "student_id",
                "student_name",
                "score_percentage",
                "accuracy",
                "miss_rate",
                "batch_percentile",
            ],
        ),
        "",
        "## 3. Assessment Trends",
        "",
        markdown_table(
            report.assessment_history,
            [
                "test_number",
                "students_count",
                "accuracy",
                "score_percentage",
                "miss_rate",
            ],
        ),
        "",
        "## 4. Chapter Performance",
        "",
        markdown_table(
            report.chapter_performance,
            [
                "subject",
                "chapter",
                "total_questions",
                "accuracy",
                "miss_rate",
                "affected_student_percentage",
            ],
        ),
        "",
        "## 5. Chapter Miss-Rate Matrix (%)",
        "",
        markdown_table(
            report.miss_rate_heatmap.reset_index()
        ),
        "",
        "## 6. Reteaching Priorities",
        "",
        markdown_table(
            report.reteaching_priorities,
            [
                "subject",
                "chapter",
                "miss_rate",
                "affected_students",
                "priority_score",
                "recommended_action",
            ],
        ),
        "",
        "## 7. Students Requiring Faculty Review",
        "",
        markdown_table(
            flagged,
            [
                "student_id",
                "student_name",
                "accuracy",
                "miss_rate",
                "skip_rate",
                "attention_reason",
            ],
        ),
        "",
        "## 8. Batch Error DNA",
        "",
        markdown_table(
            report.error_dna["distribution"],
            [
                "label",
                "count",
                "percentage_of_errors",
            ],
        ),
        "",
        "## 9. Batch Time-Confidence Matrix",
        "",
        markdown_table(
            report.time_confidence["distribution"],
            [
                "label",
                "count",
                "percentage_of_questions",
            ],
        ),
        "",
        "## 10. Limitations and Next Data Needed",
        "",
    ]

    lines.extend(
        f"- {limitation}"
        for limitation in report.limitations
    )

    lines.extend([
        "",
        "### Additional evidence required",
        "",
        "- Reliable question identifiers and difficulty calibration.",
        "- Faculty-reviewed student reasoning and error labels.",
        "- Verified prerequisite mappings.",
        "- Longitudinal learning outcomes after interventions.",
    ])

    return "\n".join(lines)