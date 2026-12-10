"""Error DNA visualization functions."""

import pandas as pd
import plotly.graph_objects as go

from src.ui.charts import apply_chart_theme

from src.intelligence.error_dna_config import (
    ERROR_COLORS,
)


def error_distribution_chart(
    distribution: pd.DataFrame,
) -> go.Figure:

    ordered = distribution.sort_values("count")

    colors = [
        ERROR_COLORS.get(category, "#8B949E")
        for category in ordered["error_category"]
    ]

    figure = go.Figure(
        go.Bar(
            x=ordered["count"],
            y=ordered["label"],
            orientation="h",
            marker_color=colors,
            text=ordered["count"],
            textposition="auto",
            customdata=ordered[
                ["percentage_of_errors", "marks_lost"]
            ].to_numpy(),
            hovertemplate=(
                "%{y}<br>"
                "Questions: %{x}<br>"
                "Share of errors: %{customdata[0]:.1f}%<br>"
                "Associated marks lost: %{customdata[1]}"
                "<extra></extra>"
            ),
        )
    )

    figure.update_layout(
        xaxis_title="Missed questions",
    )

    figure.update_yaxes(automargin=True)

    return apply_chart_theme(
        figure,
        height=380,
    )


def error_confidence_chart(summary: dict) -> go.Figure:

    figure = go.Figure(
        go.Bar(
            x=["Low", "Moderate", "High"],
            y=[
                summary["low_confidence_errors"],
                summary["moderate_confidence_errors"],
                summary["high_confidence_errors"],
            ],
            marker_color=[
                "#BD8B36",
                "#627C9C",
                "#23645D",
            ],
            textposition="auto",
        )
    )

    figure.update_layout(
        xaxis_title="Heuristic evidence strength",
        yaxis_title="Classified errors",
    )

    return apply_chart_theme(
        figure,
        height=320,
    )