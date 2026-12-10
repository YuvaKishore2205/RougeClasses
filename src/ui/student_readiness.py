"""Student readiness dashboard tab."""

import pandas as pd
import streamlit as st

from src.ui.readiness_charts import (
    readiness_gauge,
    readiness_history_chart,
)

from src.ui.formatters import (
    humanize_label,
)


def render_student_readiness(report) -> None:

    analysis = report.readiness

    current = analysis["current"]

    score = current.readiness_score

    st.subheader("Student readiness")

    st.caption(
        "A transparent diagnostic index based on "
        "recent assessment performance."
    )

    if score is None:

        st.warning(
            "Insufficient assessment evidence "
            "to calculate readiness."
        )

    else:

        left, right = st.columns([1, 1.5])

        with left:

            st.plotly_chart(
                readiness_gauge(float(score)),
                use_container_width=True,
                key="student_readiness_gauge",
            )

        with right:

            st.markdown("**Readiness interpretation**")

            details = current.to_dict()

            band = details.get(
                "readiness_band",
                details.get("band", "Unavailable"),
            )

            st.markdown(
                f"### {humanize_label(band)}"
            )

            st.write(
                "Assessments used:",
                ", ".join(
                    str(number)
                    for number in current.assessments_used
                ),
            )

            st.caption(
                "Readiness is not an official examination "
                "qualification or rank prediction."
            )

    st.subheader("Readiness history")

    history = analysis.get("history")

    if isinstance(history, list):

        history = pd.DataFrame(history)

    if (
        isinstance(history, pd.DataFrame)
        and not history.empty
        and {
            "test_number",
            "readiness_score",
        }.issubset(history.columns)
    ):

        st.plotly_chart(
            readiness_history_chart(history),
            use_container_width=True,
            key="student_readiness_history",
        )

    else:

        st.caption(
            "Readiness history is not available "
            "in the expected chart format."
        )

    st.subheader("Readiness components")

    st.dataframe(
        pd.DataFrame({
            "Component": [
                "Score achievement",
                "Accuracy",
                "Attempt coverage",
                "Timing efficiency",
            ],
            "Default weight": [
                "45%",
                "30%",
                "15%",
                "10%",
            ],
        }),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Calculated readiness details"):

        from src.data.quality_report import make_json_safe

        st.json(
            make_json_safe(current.to_dict())
        )

    with st.expander("Readiness trend details"):

        from src.data.quality_report import make_json_safe

        st.json(
            make_json_safe(analysis.get("trend"))
        )

    st.info(
        "The readiness index uses manually configured "
        "weights and thresholds. It has not been calibrated "
        "against actual JEE or NEET outcomes."
    )