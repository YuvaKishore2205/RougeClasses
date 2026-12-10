"""Teacher intelligence visualizations."""

import pandas as pd
import plotly.graph_objects as go

from src.ui.charts import apply_chart_theme


def chapter_heatmap_chart(
    matrix: pd.DataFrame,
    metric: str = "miss_rate",
) -> go.Figure:

    if metric not in ("miss_rate", "accuracy"):
        raise ValueError("Invalid heatmap metric.")

    colorscale = [
        [0.0, "#548568"],
        [0.5, "#E8D6A8"],
        [1.0, "#B54C4C"],
    ]

    if metric == "accuracy":
        colorscale = [
            [0.0, "#B54C4C"],
            [0.5, "#E8D6A8"],
            [1.0, "#548568"],
        ]

    labels = matrix.apply(
        lambda column: column.map(
            lambda value: (
                f"{value:.0f}%"
                if pd.notna(value)
                else ""
            )
        )
    )

    figure = go.Figure(
        go.Heatmap(
            z=matrix.to_numpy(dtype=float),
            x=matrix.columns.tolist(),
            y=matrix.index.tolist(),
            zmin=0,
            zmax=100,
            colorscale=colorscale,
            text=labels.to_numpy(),
            texttemplate="%{text}",
            hoverongaps=False,
            xgap=2,
            ygap=2,
            colorbar={
                "title": (
                    "Miss rate (%)"
                    if metric == "miss_rate"
                    else "Accuracy (%)"
                )
            },
            hovertemplate=(
                "Student: %{y}<br>"
                "Chapter: %{x}<br>"
                "Value: %{z:.1f}%"
                "<extra></extra>"
            ),
        )
    )

    figure.update_xaxes(
        tickangle=-45,
        automargin=True,
    )

    figure.update_yaxes(
        autorange="reversed",
    )

    return apply_chart_theme(
        figure,
        height=max(
            450,
            len(matrix) * 28 + 180,
        ),
    )


def student_comparison_chart(
    dataframe: pd.DataFrame,
) -> go.Figure:

    ordered = dataframe.sort_values(
        "score_percentage"
    )

    figure = go.Figure(
        go.Bar(
            x=ordered["score_percentage"],
            y=ordered["student_id"],
            orientation="h",
            marker_color="#23645D",
            customdata=ordered[
                ["student_name", "accuracy"]
            ].to_numpy(),
            hovertemplate=(
                "%{customdata[0]}<br>"
                "Score: %{x:.1f}%<br>"
                "Accuracy: %{customdata[1]:.1f}%"
                "<extra></extra>"
            ),
        )
    )

    figure.add_vline(
        x=ordered["score_percentage"].mean(),
        line_dash="dash",
        line_color="#BD8B36",
        annotation_text="Cohort mean",
    )

    figure.update_xaxes(
        title="Cumulative score percentage"
    )

    return apply_chart_theme(
        figure,
        height=max(
            350,
            len(ordered) * 27 + 100,
        ),
    )


def reteaching_priority_chart(
    dataframe: pd.DataFrame,
) -> go.Figure:

    ordered = dataframe.sort_values(
        "priority_score"
    )

    labels = (
        ordered["subject"]
        + " / "
        + ordered["chapter"]
    )

    figure = go.Figure(
        go.Bar(
            x=ordered["priority_score"],
            y=labels,
            orientation="h",
            marker_color="#B54C4C",
            text=ordered[
                "priority_score"
            ].round(1),
            textposition="auto",
        )
    )

    figure.update_xaxes(
        range=[0, 100],
        title="Reteaching priority score",
    )

    figure.update_yaxes(
        automargin=True
    )

    return apply_chart_theme(
        figure,
        height=350,
    )