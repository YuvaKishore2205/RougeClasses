"""Reusable student intelligence visualizations."""

import pandas as pd

import plotly.graph_objects as go

from src.ui.charts import apply_chart_theme


COLORS = {
    "graphite": "#252B32",
    "teal": "#23645D",
    "green": "#548568",
    "ochre": "#BD8B36",
    "red": "#B54C4C",
    "neutral": "#8B949E",
    "blue": "#627C9C",
}


def assessment_trend_chart(
    history: pd.DataFrame,
) -> go.Figure:

    figure = go.Figure()

    metrics = {
        "score_percentage": (
            "Score percentage",
            COLORS["teal"],
        ),
        "accuracy": (
            "Accuracy",
            COLORS["blue"],
        ),
        "attempt_rate": (
            "Attempt rate",
            COLORS["green"],
        ),
    }

    ordered = history.sort_values("test_number")

    for column, (label, color) in metrics.items():

        figure.add_trace(
            go.Scatter(
                x=ordered["test_number"],
                y=ordered[column],
                mode="lines+markers",
                name=label,
                line={
                    "color": color,
                    "width": 2.5,
                },
                marker={"size": 7},
                connectgaps=False,
                hovertemplate=(
                    "Assessment %{x}<br>"
                    "%{y:.1f}%<extra></extra>"
                ),
            )
        )

    figure.update_layout(
        xaxis_title="Assessment",
        yaxis_title="Percentage",
        legend={
            "orientation": "h",
            "y": 1.15,
        },
    )

    figure.update_xaxes(
        tickmode="linear",
        dtick=1,
    )

    return apply_chart_theme(
        figure,
        height=350,
    )


def response_distribution_chart(metrics) -> go.Figure:

    figure = go.Figure(
        go.Pie(
            labels=[
                "Correct",
                "Incorrect",
                "Skipped",
            ],
            values=[
                metrics.correct,
                metrics.incorrect,
                metrics.skipped,
            ],
            hole=0.68,
            sort=False,
            marker={
                "colors": [
                    COLORS["green"],
                    COLORS["red"],
                    COLORS["neutral"],
                ]
            },
            textinfo="percent",
            hovertemplate=(
                "%{label}: %{value} questions"
                "<extra></extra>"
            ),
        )
    )

    figure.add_annotation(
        text=(
            f"<b>{metrics.total_questions}</b>"
            "<br>Questions"
        ),
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 15},
    )

    figure.update_layout(
        legend={
            "orientation": "h",
            "y": -0.15,
        },
    )

    return apply_chart_theme(
        figure,
        height=320,
    )


def subject_performance_chart(
    dataframe: pd.DataFrame,
) -> go.Figure:

    figure = go.Figure()

    for column, label, color in [
        ("correct", "Correct", COLORS["green"]),
        ("incorrect", "Incorrect", COLORS["red"]),
        ("skipped", "Skipped", COLORS["neutral"]),
    ]:

        figure.add_trace(
            go.Bar(
                x=dataframe["subject"],
                y=dataframe[column],
                name=label,
                marker_color=color,
                hovertemplate=(
                    "%{x}<br>"
                    "%{y} questions<extra></extra>"
                ),
            )
        )

    figure.update_layout(
        barmode="stack",
        yaxis_title="Questions",
        legend={
            "orientation": "h",
            "y": 1.15,
        },
    )

    return apply_chart_theme(
        figure,
        height=350,
    )


def academic_accuracy_chart(
    dataframe: pd.DataFrame,
    level: str = "chapter",
) -> go.Figure:

    if level not in (
        "subject",
        "chapter",
        "topic",
        "difficulty",
    ):
        raise ValueError("Unsupported academic level.")

    ordered = (
        dataframe
        .dropna(subset=["accuracy"])
        .sort_values("accuracy")
        .copy()
    )

    if level == "topic":

        labels = (
            ordered["subject"]
            + " / "
            + ordered["chapter"]
            + " / "
            + ordered["topic"]
        )

    elif level == "chapter":

        labels = (
            ordered["subject"]
            + " / "
            + ordered["chapter"]
        )

    else:

        labels = ordered[level]

    colors = [
        COLORS["green"] if value >= 75
        else COLORS["red"] if value <= 40
        else COLORS["ochre"]
        for value in ordered["accuracy"]
    ]

    figure = go.Figure(
        go.Bar(
            x=ordered["accuracy"],
            y=labels,
            orientation="h",
            marker_color=colors,
            customdata=ordered[
                ["total_questions", "attempted"]
            ].to_numpy(),
            hovertemplate=(
                "%{y}<br>"
                "Accuracy: %{x:.1f}%<br>"
                "Questions: %{customdata[0]}<br>"
                "Attempted: %{customdata[1]}"
                "<extra></extra>"
            ),
        )
    )

    figure.update_xaxes(
        range=[0, 100],
        title="Attempted-question accuracy (%)",
    )

    figure.update_yaxes(
        automargin=True,
    )

    return apply_chart_theme(
        figure,
        height=max(
            300,
            len(ordered) * 32 + 100,
        ),
    )


def learning_priority_chart(
    priorities: pd.DataFrame,
) -> go.Figure:

    ordered = priorities.sort_values(
        "priority_score"
    )

    labels = (
        ordered["subject"]
        + " / "
        + ordered["topic"]
    )

    figure = go.Figure(
        go.Bar(
            x=ordered["priority_score"],
            y=labels,
            orientation="h",
            marker_color=COLORS["teal"],
            text=ordered[
                "priority_score"
            ].round(1),
            textposition="auto",
            customdata=ordered[
                ["miss_rate", "marks_lost"]
            ].to_numpy(),
            hovertemplate=(
                "%{y}<br>"
                "Priority: %{x:.1f}<br>"
                "Miss rate: %{customdata[0]:.1f}%<br>"
                "Marks lost: %{customdata[1]:.0f}"
                "<extra></extra>"
            ),
        )
    )

    figure.update_xaxes(
        range=[0, 100],
        title="Heuristic priority score",
    )

    return apply_chart_theme(
        figure,
        height=280,
    )