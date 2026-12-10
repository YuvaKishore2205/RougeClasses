
"""Reusable analytical charts for RougeClasses."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.ui.theme import COLORS, FONTS


def apply_chart_theme(
    figure: go.Figure,
    height: int = 350,
) -> go.Figure:
    """Apply the RougeClasses analytical design system."""

    figure.update_layout(
        height=height,
        paper_bgcolor=COLORS["surface"],
        plot_bgcolor=COLORS["surface"],
        font={
            "family": FONTS["primary"],
            "size": 12,
            "color": COLORS["graphite"],
        },
        margin={
            "l": 20,
            "r": 16,
            "t": 24,
            "b": 24,
        },
        hoverlabel={
            "bgcolor": COLORS["graphite"],
            "font_color": "#FFFFFF",
            "font_family": FONTS["primary"],
        },
        legend_title_text="",
    )

    figure.update_xaxes(
        gridcolor=COLORS["gridline"],
        linecolor=COLORS["border"],
        zeroline=False,
        tickfont={"size": 11, "color": COLORS["text_secondary"]},
    )

    figure.update_yaxes(
        gridcolor=COLORS["gridline"],
        linecolor=COLORS["border"],
        zeroline=False,
        tickfont={"size": 11, "color": COLORS["text_secondary"]},
    )

    return figure


def dataset_inventory_chart(
    inventory: pd.DataFrame,
) -> go.Figure:
    """Visualize the number of records in each dataset."""

    figure = px.bar(
        inventory,
        x="Dataset",
        y="Rows",
        text="Rows",
        color_discrete_sequence=[
            COLORS["deep_teal"]
        ],
    )

    figure.update_traces(
        texttemplate="%{y:,}",
        textposition="outside",
        cliponaxis=False,
    )

    figure.update_layout(
        showlegend=False,
        xaxis_title=None,
        yaxis_title="Records",
    )

    if not inventory.empty:

        maximum = inventory["Rows"].max()

        figure.update_yaxes(
            range=[0, max(1, maximum * 1.2)]
        )

    return apply_chart_theme(figure)


def validation_severity_chart(
    severity_counts: dict,
) -> go.Figure:
    """Display validation issue counts by severity."""

    severity_colors = {
        "critical": COLORS["muted_red"],
        "error": COLORS["muted_red"],
        "warning": COLORS["ochre"],
        "info": COLORS["deep_teal"],
        "success": COLORS["sage_green"],
    }

    dataframe = pd.DataFrame([
        {
            "Severity": str(severity).lower(),
            "Issues": count,
        }
        for severity, count in severity_counts.items()
    ])

    if dataframe.empty:

        return apply_chart_theme(
            go.Figure(),
            height=300,
        )

    figure = px.bar(
        dataframe,
        x="Severity",
        y="Issues",
        color="Severity",
        color_discrete_map=severity_colors,
        text="Issues",
    )

    figure.update_traces(
        textposition="outside",
        cliponaxis=False,
    )

    figure.update_layout(
        showlegend=False,
        xaxis_title=None,
        yaxis_title="Validation issues",
    )

    figure.update_yaxes(
        rangemode="tozero",
        dtick=1,
    )

    return apply_chart_theme(
        figure,
        height=300,
    )


def expected_time_chart(
    references: dict,
) -> go.Figure:
    """Visualize difficulty-based timing references."""

    difficulty_order = [
        "easy",
        "medium",
        "hard",
    ]

    dataframe = pd.DataFrame([
        {
            "Difficulty": difficulty.title(),
            "Expected seconds": references[difficulty],
        }
        for difficulty in difficulty_order
        if difficulty in references
    ])

    if dataframe.empty:

        return apply_chart_theme(
            go.Figure(),
            height=300,
        )

    figure = px.bar(
        dataframe,
        x="Difficulty",
        y="Expected seconds",
        color="Difficulty",
        color_discrete_map={
            "Easy": COLORS["sage_green"],
            "Medium": COLORS["deep_teal"],
            "Hard": COLORS["graphite"],
        },
        text="Expected seconds",
    )

    figure.update_traces(
        texttemplate="%{y} s",
        textposition="outside",
        cliponaxis=False,
    )

    figure.update_layout(
        showlegend=False,
        xaxis_title=None,
        yaxis_title="Expected time (seconds)",
    )

    figure.update_yaxes(
        range=[
            0,
            dataframe["Expected seconds"].max() * 1.25,
        ]
    )

    return apply_chart_theme(
        figure,
        height=300,
    )
