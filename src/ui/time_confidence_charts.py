"""Time-Confidence Matrix visualizations."""

import plotly.graph_objects as go

from src.ui.charts import apply_chart_theme


QUADRANT_COLORS = {
    "fast_correct": "#548568",
    "slow_correct": "#23645D",
    "fast_incorrect": "#BD8B36",
    "slow_incorrect": "#B54C4C",
}


def time_confidence_matrix(distribution) -> go.Figure:

    counts = distribution.set_index(
        "quadrant"
    )["count"].to_dict()

    figure = go.Figure()

    quadrants = [
        (
            "fast_correct",
            "Fast correct",
            0.5,
            1.5,
        ),
        (
            "slow_correct",
            "Slow correct",
            1.5,
            1.5,
        ),
        (
            "fast_incorrect",
            "Fast incorrect",
            0.5,
            0.5,
        ),
        (
            "slow_incorrect",
            "Slow incorrect",
            1.5,
            0.5,
        ),
    ]

    for key, label, x, y in quadrants:

        count = counts.get(key, 0)

        figure.add_shape(
            type="rect",
            x0=x - 0.48,
            x1=x + 0.48,
            y0=y - 0.48,
            y1=y + 0.48,
            fillcolor=QUADRANT_COLORS[key],
            line={"width": 0},
            opacity=0.90,
        )

        figure.add_annotation(
            x=x,
            y=y,
            text=(
                f"<b>{label}</b><br>"
                f"<span style='font-size:26px'>"
                f"{count}</span>"
            ),
            showarrow=False,
            font={
                "color": "#FFFFFF",
                "size": 13,
            },
        )

    figure.update_xaxes(
        range=[0, 2],
        tickvals=[0.5, 1.5],
        ticktext=["Fast", "Slow"],
        title="Difficulty-adjusted response time",
        showgrid=False,
        fixedrange=True,
    )

    figure.update_yaxes(
        range=[0, 2],
        tickvals=[0.5, 1.5],
        ticktext=["Incorrect", "Correct"],
        showgrid=False,
        fixedrange=True,
    )

    return apply_chart_theme(
        figure,
        height=350,
    )


def timing_distribution_chart(distribution) -> go.Figure:

    colors = [
        QUADRANT_COLORS.get(key, "#8B949E")
        for key in distribution["quadrant"]
    ]

    figure = go.Figure(
        go.Bar(
            x=distribution["label"],
            y=distribution["count"],
            marker_color=colors,
            text=distribution["count"],
            textposition="auto",
        )
    )

    figure.update_layout(
        yaxis_title="Questions",
    )

    return apply_chart_theme(
        figure,
        height=350,
    )