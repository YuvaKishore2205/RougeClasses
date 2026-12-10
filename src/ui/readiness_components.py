"""Explainable readiness component visualization."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.ui.charts import apply_chart_theme

from src.ui.formatters import humanize_label


def readiness_component_chart(components):

    records = []

    for component in components:

        if component.contribution is None:
            continue

        maximum = component.weight * 100

        records.append({
            "component": humanize_label(component.name),
            "contribution": component.contribution,
            "remaining": max(
                0,
                maximum - component.contribution,
            ),
            "maximum": maximum,
        })

    dataframe = pd.DataFrame(records)

    figure = go.Figure()

    if dataframe.empty:

        return apply_chart_theme(
            figure,
            height=300,
        )

    figure.add_trace(
        go.Bar(
            y=dataframe["component"],
            x=dataframe["contribution"],
            name="Earned contribution",
            orientation="h",
            marker_color="#23645D",
        )
    )

    figure.add_trace(
        go.Bar(
            y=dataframe["component"],
            x=dataframe["remaining"],
            name="Contribution gap",
            orientation="h",
            marker_color="#DFE3DE",
        )
    )

    figure.update_layout(
        barmode="stack",
        xaxis_title="Readiness contribution points",
    )

    figure.update_yaxes(
        autorange="reversed",
        automargin=True,
    )

    return apply_chart_theme(
        figure,
        height=320,
    )


def render_readiness_components(current) -> None:

    if not current.components:

        st.info(
            "Readiness components require additional evidence."
        )

        return

    records = []

    for component in current.components:

        records.append({
            "Component": humanize_label(component.name),
            "Value": component.value,
            "Weight (%)": component.weight * 100,
            "Contribution": component.contribution,
            "Maximum": component.weight * 100,
        })

    st.plotly_chart(
        readiness_component_chart(
            current.components
        ),
        use_container_width=True,
        key="readiness_component_contributions",
    )

    st.dataframe(
        pd.DataFrame(records),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Component calculation details"):

        for component in current.components:

            st.markdown(
                f"**{humanize_label(component.name)}**"
            )

            st.write(component.explanation)

            st.caption(
                f"Numerator: {component.numerator} | "
                f"Denominator: {component.denominator}"
            )

    st.caption(
        "Contribution gaps show mathematical headroom "
        "in the readiness index, not guaranteed future improvement."
    )