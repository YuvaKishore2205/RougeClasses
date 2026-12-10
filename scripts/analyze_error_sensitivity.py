
"""Generate Error DNA sensitivity analysis outputs."""

import json

import matplotlib.pyplot as plt

from src.config import (
    DOCS_DIR,
    SAMPLE_OUTPUTS_DIR,
)

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_sensitivity import (
    run_sensitivity_analysis,
)


def main() -> int:

    output_dir = (
        SAMPLE_OUTPUTS_DIR / "error_sensitivity"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    DOCS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataframe = load_processed_attempts()

    print("Running Error DNA sensitivity analysis...")

    result = run_sensitivity_analysis(dataframe)

    summary = result["summary"]

    comparison = result["comparison"]

    distribution = result["distribution"]

    summary.to_csv(
        output_dir / "configuration_summary.csv",
        index=False,
    )

    comparison.to_csv(
        output_dir / "classification_agreement.csv",
        index=False,
    )

    distribution.to_csv(
        output_dir / "category_distribution.csv",
        index=False,
    )

    for name, matrix in result[
        "transition_matrices"
    ].items():

        matrix.to_csv(
            output_dir / f"{name}_transition_matrix.csv"
        )

    (
        output_dir / "configurations.json"
    ).write_text(
        json.dumps(
            result["configurations"],
            indent=2,
        ),
        encoding="utf-8",
    )

    colors = [
        "#23645D",
        "#548568",
        "#BD8B36",
    ]

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.bar(
        summary["configuration"],
        summary["classification_coverage"],
        color=colors,
    )

    ax.set_title(
        "Error DNA Classification Coverage"
    )

    ax.set_ylabel("Coverage (%)")

    ax.set_ylim(0, 100)

    ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()

    fig.savefig(
        output_dir / "classification_coverage.png",
        dpi=180,
    )

    plt.close(fig)

    pivot = distribution.pivot(
        index="configuration",
        columns="error_category",
        values="percentage_of_errors",
    )

    ax = pivot.plot(
        kind="bar",
        stacked=True,
        figsize=(12, 6),
        colormap="tab20",
    )

    ax.set_title(
        "Error Category Distribution by Configuration"
    )

    ax.set_ylabel("Percentage of errors")

    ax.set_xlabel("Configuration")

    ax.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left",
    )

    ax.figure.tight_layout()

    ax.figure.savefig(
        output_dir / "category_distribution.png",
        dpi=180,
    )

    plt.close(ax.figure)

    lines = [
        "# Error DNA Sensitivity Analysis",
        "",
        "## Objective",
        "",
        "Evaluate classification stability under "
        "alternative heuristic configurations.",
        "",
        "## Dataset",
        "",
        f"- Question-level records: {len(dataframe):,}",
        "- Fully synthetic assessment data.",
        "",
        "## Configuration Results",
        "",
        "| Configuration | Errors | Classified | Coverage |",
        "|---|---:|---:|---:|",
    ]

    for row in summary.itertuples(index=False):

        coverage = row.classification_coverage

        coverage_text = (
            f"{coverage:.2f}%"
            if coverage is not None
            else "N/A"
        )

        lines.append(
            f"| {row.configuration} "
            f"| {row.total_errors} "
            f"| {row.classified_errors} "
            f"| {coverage_text} |"
        )

    lines.extend([
        "",
        "## Agreement with Balanced Configuration",
        "",
        "| Configuration | Changed | Agreement |",
        "|---|---:|---:|",
    ])

    for row in comparison.itertuples(index=False):

        agreement = row.agreement_percentage

        agreement_text = (
            f"{agreement:.2f}%"
            if agreement is not None
            else "N/A"
        )

        lines.append(
            f"| {row.configuration} "
            f"| {row.changed} "
            f"| {agreement_text} |"
        )

    lines.extend([
        "",
        "## Interpretation",
        "",
        "Higher coverage does not establish better accuracy.",
        "The balanced configuration remains the default.",
        "",
        "## Limitations",
        "",
    ])

    lines.extend(
        f"- {limitation}"
        for limitation in result["limitations"]
    )

    report_path = (
        DOCS_DIR / "ERROR_DNA_SENSITIVITY_REPORT.md"
    )

    report_path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print("\nCONFIGURATION SUMMARY")

    print(
        summary[
            [
                "configuration",
                "total_errors",
                "classified_errors",
                "classification_coverage",
            ]
        ].round(2).to_string(index=False)
    )

    print("\nCLASSIFICATION AGREEMENT")

    print(
        comparison.round(2).to_string(index=False)
    )

    print("\nOutputs:", output_dir)

    print("Report:", report_path)

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
