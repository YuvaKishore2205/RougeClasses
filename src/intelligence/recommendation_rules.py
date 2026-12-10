"""Evidence-to-intervention recommendation mapping."""


RECOMMENDATION_VERSION = "1.0.0"


STRATEGIES = {

    "conceptual_gap": {
        "title": "Rebuild conceptual understanding",
        "actions": (
            "Revise core definitions and formulas.",
            "Explain the concept without referring to notes.",
            "Solve foundational questions before advanced problems.",
            "Review incorrect answers with faculty if confusion persists.",
        ),
        "questions": 15,
        "minutes": 90,
        "success": "Answer at least 12 of 15 practice questions correctly.",
    },

    "procedural_slip": {
        "title": "Improve problem-solving procedure",
        "actions": (
            "Review worked examples.",
            "Write every intermediate calculation step.",
            "Compare the solution sequence with a verified solution.",
            "Maintain a log of repeated procedural mistakes.",
        ),
        "questions": 12,
        "minutes": 75,
        "success": "Solve at least 10 of 12 questions with correct steps.",
    },

    "time_pressure": {
        "title": "Improve time management",
        "actions": (
            "Practice selecting questions by difficulty.",
            "Complete short difficulty-adjusted timed sets.",
            "Move past difficult questions and revisit them later.",
            "Review incorrect and skipped responses after practice.",
        ),
        "questions": 15,
        "minutes": 60,
        "success": (
            "Answer at least 12 of 15 questions correctly "
            "while monitoring difficulty-adjusted timing."
        ),
    },

    "careless_misread": {
        "title": "Improve reading and verification habits",
        "actions": (
            "Identify exactly what each question asks.",
            "Underline important conditions, units and signs.",
            "Check calculations before selecting an answer.",
            "Record avoidable mistakes in an error log.",
        ),
        "questions": 15,
        "minutes": 60,
        "success": (
            "Answer at least 13 of 15 questions correctly "
            "using a verification checklist."
        ),
    },

    "slow_correct": {
        "title": "Build problem-solving fluency",
        "actions": (
            "Review efficient solution methods.",
            "Practice familiar question types.",
            "Gradually reduce solving time without sacrificing accuracy.",
        ),
        "questions": 12,
        "minutes": 60,
        "success": (
            "Answer at least 10 of 12 questions correctly "
            "and compare timing with difficulty benchmarks."
        ),
    },

    "high_skip_rate": {
        "title": "Improve question coverage",
        "actions": (
            "Identify why questions were skipped.",
            "Attempt foundational questions without time pressure.",
            "Separate unfamiliar concepts from time-management issues.",
            "Avoid blind guessing under negative marking.",
        ),
        "questions": 10,
        "minutes": 60,
        "success": (
            "Attempt all 10 diagnostic practice questions "
            "and document remaining difficulties."
        ),
    },

    "insufficient_evidence": {
        "title": "Investigate the learning gap",
        "actions": (
            "Complete a short diagnostic practice set.",
            "Record confidence and intermediate solution steps.",
            "Review mistakes with a teacher.",
            "Identify the cause before choosing targeted remediation.",
        ),
        "questions": 10,
        "minutes": 60,
        "success": (
            "Complete the diagnostic set and document "
            "the observed causes of mistakes."
        ),
    },
}


def get_recommendation_strategy(strategy: str) -> dict:

    if strategy not in STRATEGIES:
        strategy = "insufficient_evidence"

    return STRATEGIES[strategy].copy()