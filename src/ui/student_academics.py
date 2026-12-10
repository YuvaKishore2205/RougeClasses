"""Academic strengths and learning gap visualization."""

import streamlit as st

from src.ui.student_components import (
    render_academic_table,
)

from src.ui.student_charts import (
    academic_accuracy_chart,
)

from src.ui.formatters import (
    format_percentage,
)


LEVELS = {
    "Subject": "subjects",
    "Chapter": "chapters",
    "Topic": "topics",
    "Difficulty": "difficulty",
}


def render_diagnostic_cards(
    dataframe,
    empty_message: str,
) -> None:

    if dataframe.empty:

        st.info(empty_message)
        return

    for _, row in dataframe.iterrows():

        label = row.get(
            "topic",
            row.get(
                "chapter",
                row.get(
                    "subject",
                    row.get("difficulty", "Academic area"),
                ),
            ),
        )

        with st.container(border=True):

            st.markdown(f"**{label}**")

            st.caption(
                str(row.get("subject", ""))
            )

            left, right = st.columns(2)

            left.metric(
                "Accuracy",
                format_percentage(row["accuracy"]),
            )

            right.metric(
                "Miss rate",
                format_percentage(row["miss_rate"]),
            )

            st.write(
                row.get("diagnostic_reason", "")
            )

            st.caption(
                row.get("evidence_summary", "")
            )


def render_student_academics(report) -> None:

    performance = report.performance

    st.subheader("Academic strengths and gaps")

    level_label = st.segmented_control(
        "Academic level",
        options=list(LEVELS),
        default="Chapter",
        key="academic_level",
    )

    level_label = level_label or "Chapter"

    level = LEVELS[level_label]

    dataframe = (
        performance.academic_breakdown[level]
    )
    st.write(list(performance.diagnostics.keys()))

    diagnostics = performance.diagnostics[level]

    left, right = st.columns(2)

    with left:

        st.markdown("**Demonstrated strengths**")

        render_diagnostic_cards(
            diagnostics["strengths"],
            "No sufficiently supported strengths.",
        )

    with right:

        st.markdown("**Areas requiring attention**")

        render_diagnostic_cards(
            diagnostics["weaknesses"],
            "No sufficiently supported weaknesses.",
        )

    st.divider()

    st.subheader(f"{level_label} accuracy")

    st.caption(
        "Accuracy excludes skipped questions. "
        "Review miss rate and evidence counts alongside accuracy."
    )

    st.plotly_chart(
        academic_accuracy_chart(
            dataframe,
            level_label.lower(),
        ),
        use_container_width=True,
        key=f"academic_accuracy_{level}",
    )

    st.subheader("Detailed academic breakdown")

    render_academic_table(dataframe)

    with st.expander("Additional attention areas"):

        render_academic_table(
            diagnostics["attention_areas"]
        )