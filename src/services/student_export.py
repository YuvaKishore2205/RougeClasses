"""Student intelligence report exports."""

from src.services.report_serializer import (
    serialize_json,
    markdown_table,
    format_percent,
    format_value,
)


def build_student_export(report) -> dict:

    performance = report.performance

    error_dna = performance.error_dna or {}

    timing = performance.time_confidence

    return {
        "report_type": "student_intelligence",
        "profile": performance.profile,
        "through_test_number": report.through_test_number,
        "generated_at": performance.generated_at,

        "overall_performance": (
            performance.overall_performance
        ),

        "latest_performance": (
            performance.latest_performance
        ),

        "assessment_history": (
            performance.assessment_history
        ),

        "trends": performance.trends,

        "academic_breakdown": (
            performance.academic_breakdown
        ),

        "diagnostics": performance.diagnostics,

        "error_dna": {
            "summary": error_dna.get("summary"),
            "distribution": error_dna.get("distribution"),
            "hotspots": error_dna.get("hotspots"),
            "evidence_examples": error_dna.get(
                "evidence_examples"
            ),
            "limitations": error_dna.get("limitations"),
        },

        "time_confidence": {
            "indicators": timing["indicators"],
            "distribution": timing["distribution"],
            "by_subject": timing["by_subject"],
        },

        "readiness": report.readiness,

        "learning_priorities": (
            report.learning_priorities
        ),

        "recommendations": report.recommendations,

        "study_plan": report.study_plan,

        "limitations": report.limitations,
    }


def export_student_json(report) -> str:

    return serialize_json(
        build_student_export(report)
    )


def export_student_markdown(report) -> str:

    performance = report.performance

    profile = performance.profile

    overall = performance.overall_performance

    latest = performance.latest_performance

    readiness = report.readiness["current"]

    lines = [
        "# RougeClasses — Student Intelligence Report",
        "",
        f"**Student:** {profile.student_name}",
        f"**Student ID:** {profile.student_id}",
        f"**Exam track:** {profile.exam_track}",
        f"**Batch:** {profile.batch_id}",
        f"**Through assessment:** {report.through_test_number}",
        f"**Generated:** {performance.generated_at}",
        "",
        "## 1. Performance Summary",
        "",
        f"- Cumulative score: {overall.score}/{overall.max_score}",
        f"- Latest score: {latest.score}/{latest.max_score}",
        f"- Accuracy: {format_percent(overall.accuracy)}",
        f"- Attempt rate: {format_percent(overall.attempt_rate)}",
        f"- Miss rate: {format_percent(overall.miss_rate)}",
        f"- Total questions: {overall.total_questions}",
        f"- Correct: {overall.correct}",
        f"- Incorrect: {overall.incorrect}",
        f"- Skipped: {overall.skipped}",
        "",
        "## 2. Assessment History",
        "",
        markdown_table(
            performance.assessment_history,
            [
                "test_number",
                "score",
                "max_score",
                "accuracy",
                "miss_rate",
            ],
        ),
        "",
        "## 3. Subject Performance",
        "",
        markdown_table(
            performance.academic_breakdown["subjects"],
            [
                "subject",
                "total_questions",
                "accuracy",
                "miss_rate",
                "marks_lost",
            ],
        ),
        "",
        "## 4. Academic Strengths and Gaps",
        "",
    ]

    diagnostics = performance.diagnostics

    levels = diagnostics.get(
        "levels",
        diagnostics,
    )

    for level in ("subjects", "chapters", "topics"):

        if level not in levels:
            continue

        details = levels[level]

        lines.extend([
            f"### {level.title()}",
            "",
            "**Strengths**",
            "",
            markdown_table(
                details["strengths"],
                [
                    level.rstrip("s"),
                    "accuracy",
                    "miss_rate",
                ],
            ),
            "",
            "**Weaknesses**",
            "",
            markdown_table(
                details["weaknesses"],
                [
                    level.rstrip("s"),
                    "accuracy",
                    "miss_rate",
                ],
            ),
            "",
        ])

    error_dna = performance.error_dna

    lines.extend([
        "## 5. Error DNA",
        "",
    ])

    if error_dna is not None:

        lines.extend([
            markdown_table(
                error_dna["distribution"],
                [
                    "label",
                    "count",
                    "percentage_of_errors",
                    "mean_evidence_score",
                ],
            ),
            "",
            "Error categories represent hypotheses, "
            "not confirmed learning difficulties.",
            "",
        ])

    lines.extend([
        "## 6. Time-Confidence Matrix",
        "",
        markdown_table(
            performance.time_confidence["distribution"],
            [
                "label",
                "count",
                "percentage_of_questions",
                "interpretation",
            ],
        ),
        "",
        "## 7. Readiness Index",
        "",
        f"- Score: {format_value(readiness.readiness_score)}",
        f"- Band: {readiness.readiness_band}",
        f"- Evidence status: {readiness.evidence_status}",
        "",
        readiness.explanation,
        "",
        "## 8. Learning Priorities",
        "",
        markdown_table(
            report.learning_priorities,
            [
                "priority_rank",
                "subject",
                "chapter",
                "topic",
                "priority_score",
                "miss_rate",
            ],
        ),
        "",
        "## 9. Personalized Recommendations",
        "",
    ])

    for recommendation in report.recommendations:

        lines.extend([
            f"### {recommendation.priority_rank}. "
            f"{recommendation.topic}",
            "",
            recommendation.title,
            "",
            recommendation.reason,
            "",
        ])

        lines.extend(
            f"- {action}"
            for action in recommendation.actions
        )

        lines.extend([
            "",
            f"**Success criteria:** "
            f"{recommendation.success_criteria}",
            "",
        ])

    plan = report.study_plan

    lines.extend([
        "## 10. Personalized 48-Hour Study Plan",
        "",
        f"Active study minutes: {plan.total_study_minutes}",
        "",
        f"Additional break minutes: {plan.total_break_minutes}",
        "",
    ])

    for day in (1, 2):

        lines.extend([
            f"### Day {day}",
            "",
        ])

        for session in plan.sessions:

            if session.day != day:
                continue

            lines.extend([
                f"**Session {session.session_number}: "
                f"{session.topic} "
                f"({session.duration_minutes} min)**",
                "",
                session.instructions,
                "",
                f"Expected outcome: {session.expected_outcome}",
                "",
            ])

    lines.extend([
        "## 11. Limitations and Next Data Needed",
        "",
    ])

    lines.extend(
        f"- {limitation}"
        for limitation in report.limitations
    )

    lines.extend([
        "",
        "### Additional evidence required",
        "",
        "- Corrected unique question and attempt identifiers.",
        "- Student solution steps and reasoning.",
        "- Self-reported confidence before submission.",
        "- Verified prerequisite and question-pattern mappings.",
        "- Faculty-reviewed error cause labels.",
        "- Real examination outcomes for readiness calibration.",
    ])

    return "\n".join(lines)