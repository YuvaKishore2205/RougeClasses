"""Readiness index visualizations."""

import plotly.graph_objects as go

from src.ui.charts import apply_chart_theme


def readiness_gauge(score: float) -> go.Figure:

    if not 0 <= score <= 100:

        raise ValueError(
            "Readiness score must be between 0 and 100."
        )

    figure = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={
                "suffix": " / 100",
                "font": {"size": 30},
            },
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {
                    "color": "#23645D",
                    "thickness": 0.30,
                },
                "bgcolor": "#F7F7F2",
                "borderwidth": 0,
            },
        )
    )

    return apply_chart_theme(
        figure,
        height=280,
    )


def readiness_history_chart(history) -> go.Figure:

    ordered = history.sort_values(
        "test_number"
    )

    figure = go.Figure(
        go.Scatter(
            x=ordered["test_number"],
            y=ordered["readiness_score"],
            mode="lines+markers",
            line={
                "color": "#23645D",
                "width": 3,
            },
            marker={"size": 8},
            connectgaps=False,
            hovertemplate=(
                "Assessment %{x}<br>"
                "Readiness: %{y:.1f}"
                "<extra></extra>"
            ),
        )
    )

    figure.update_xaxes(
        title="Assessment",
        dtick=1,
    )

    figure.update_yaxes(
        title="Readiness index",
        range=[0, 100],
    )

    return apply_chart_theme(
        figure,
        height=300,
    )