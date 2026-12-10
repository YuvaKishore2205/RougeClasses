
"""Final acceptance verification for Phase 5."""

from time import perf_counter

from src.config import DOCS_DIR

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_dna import (
    ErrorDNAEngine,
)

from src.intelligence.error_analytics import (
    calculate_error_summary,
    summarize_error_distribution,
)

from src.intelligence.error_dna_config import (
    SUPPORTED_ERROR_CATEGORIES,
    UNSUPPORTED_ERROR_CATEGORIES,
)


def main() -> int:

    started = perf_counter()

    dataframe = load_processed_attempts()

    engine = ErrorDNAEngine()

    classified = engine.classify(dataframe)

    summary = calculate_error_summary(classified)

    distribution = summarize_error_distribution(
        classified
    )

    supported = classified.loc[
        classified["error_category"].isin(
            SUPPORTED_ERROR_CATEGORIES
        )
    ]

    first = classified.loc[
        classified["test_number"].eq(1)
    ]

    checks = {
        "Source records preserved": (
            len(classified) == len(dataframe)
        ),

        "Expected snapshot size": (
            len(classified) == 22500
        ),

        "Unique internal attempt identities": (
            classified["attempt_uid"].is_unique
        ),

        "Correct responses not classified": (
            classified["error_category"].eq(
                "not_applicable"
            ).sum() == 8947
        ),

        "Error count preserved": (
            summary["total_errors"] == 13553
        ),

        "Classification count conserved": (
            summary["classified_errors"]
            + summary["insufficient_evidence"]
            == summary["total_errors"]
        ),

        "Error distribution conserved": (
            distribution["count"].sum() == 13553
        ),

        "Unsupported categories excluded": (
            not classified["error_category"].isin(
                UNSUPPORTED_ERROR_CATEGORIES
            ).any()
        ),

        "Confidence scores bounded": (
            supported[
                "error_confidence_score"
            ].between(0.60, 1.0).all()
        ),

        "First-test historical isolation": (
            not first["error_category"].isin([
                "conceptual_gap",
                "procedural_slip",
                "careless_misread",
            ]).any()
        ),

        "Marks lost preserved": (
            summary["total_marks_lost"] == 66104
        ),

        "Explanations available": (
            classified[
                "error_explanation"
            ].notna().all()
            and classified[
                "error_explanation"
            ].str.strip().ne("").all()
        ),
    }

    passed = sum(
        bool(value)
        for value in checks.values()
    )

    duration = perf_counter() - started

    print("PHASE 5 — ERROR DNA VERIFICATION")

    for name, success in checks.items():

        status = "PASS" if success else "FAIL"

        print(f"[{status}] {name}")

    lines = [
        "# Phase 5 Verification Report",
        "",
        f"- Engine version: {engine.version}",
        f"- Records: {len(classified):,}",
        f"- Runtime columns: {len(classified.columns)}",
        f"- Checks passed: {passed}/{len(checks)}",
        f"- Duration: {duration:.2f} seconds",
        "",
        "## Acceptance Checks",
        "",
        "| Check | Status |",
        "|---|---|",
    ]

    for name, success in checks.items():

        status = "PASS" if success else "FAIL"

        lines.append(
            f"| {name} | {status} |"
        )

    lines.extend([
        "",
        "## Error DNA Distribution",
        "",
        "| Category | Count |",
        "|---|---:|",
    ])

    for row in distribution.itertuples(index=False):

        lines.append(
            f"| {row.label} | {row.count} |"
        )

    lines.extend([
        "",
        "## Summary",
        "",
        f"- Total errors: {summary['total_errors']}",
        f"- Supported hypotheses: "
        f"{summary['classified_errors']}",
        f"- Insufficient evidence: "
        f"{summary['insufficient_evidence']}",
        f"- Classification coverage: "
        f"{summary['classification_coverage']:.2f}%",
        "",
        "Coverage is not classification accuracy.",
    ])

    report_path = (
        DOCS_DIR / "ERROR_DNA_VERIFICATION_REPORT.md"
    )

    report_path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(
        f"\nChecks passed: {passed}/{len(checks)}"
    )

    print("Report:", report_path)

    if passed != len(checks):

        return 1

    print("\nPHASE 5 VERIFICATION PASSED")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
