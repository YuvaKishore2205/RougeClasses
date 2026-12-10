"""Application overview dashboard."""

import plotly.graph_objects as go
import streamlit as st

from src.ui.charts import apply_chart_theme
from src.ui.components import (
    card_header,
    metric_card,
    page_header,
    status_banner,
)
from src.ui.service_provider import (
    get_data_signature,
    get_processed_data,
)
from src.ui.theme import COLORS


def _navigate_to(page_name: str) -> None:
    st.session_state["active_page"] = page_name


def _build_track_trend_chart(dataframe) -> go.Figure:
    """Plot mean attempt accuracy across test numbers by exam track."""

    attempted = dataframe.loc[dataframe["is_attempted"].astype(bool)]
    grouped = (
        attempted.groupby(["exam_track", "test_number"], observed=True)["is_correct"]
        .mean()
        .mul(100)
        .reset_index(name="accuracy")
        .sort_values("test_number")
    )

    track_colors = {
        "JEE": COLORS["deep_teal"],
        "NEET": COLORS["sage_green"],
    }

    figure = go.Figure()
    for track, subset in grouped.groupby("exam_track", observed=True):
        color = track_colors.get(str(track), COLORS["graphite"])
        figure.add_trace(
            go.Scatter(
                x=subset["test_number"],
                y=subset["accuracy"],
                mode="lines+markers",
                name=str(track),
                line={"color": color, "width": 2.5, "shape": "spline"},
                marker={"size": 7, "color": color},
                hovertemplate=(
                    f"{track} · Test %{{x}}<br>"
                    "Accuracy: %{y:.1f}%<extra></extra>"
                ),
            )
        )

    figure.update_layout(
        xaxis_title="Assessment",
        yaxis_title="Accuracy (%)",
        legend={"orientation": "h", "y": -0.22, "x": 0.0},
    )
    figure.update_xaxes(tickmode="linear", dtick=1, showgrid=False)
    figure.update_yaxes(rangemode="tozero")

    return apply_chart_theme(figure, height=290)


def _build_batch_accuracy_chart(dataframe) -> go.Figure:
    """Plot attempt accuracy across coaching batches."""

    attempted = dataframe.loc[dataframe["is_attempted"].astype(bool)]
    grouped = (
        attempted.groupby(["batch_id", "exam_track"], observed=True)["is_correct"]
        .mean()
        .mul(100)
        .reset_index(name="accuracy")
        .sort_values("batch_id")
    )

    colors = [
        COLORS["deep_teal"] if track == "JEE" else COLORS["sage_green"]
        for track in grouped["exam_track"]
    ]

    figure = go.Figure(
        go.Bar(
            x=grouped["batch_id"],
            y=grouped["accuracy"],
            marker_color=colors,
            text=grouped["accuracy"].map(lambda value: f"{value:.1f}%"),
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "Batch %{x}<br>"
                "Accuracy: %{y:.1f}%<extra></extra>"
            ),
        )
    )

    figure.update_layout(
        xaxis_title=None,
        yaxis_title="Accuracy (%)",
        showlegend=False,
    )
    figure.update_xaxes(showgrid=False)
    if not grouped.empty:
        figure.update_yaxes(range=[0, min(100, grouped["accuracy"].max() * 1.22)])

    return apply_chart_theme(figure, height=290)


def render_overview() -> None:

    dataframe = get_processed_data(get_data_signature())

    total_students = int(dataframe["student_id"].nunique())
    total_tests = int(dataframe["test_number"].nunique())
    total_records = int(len(dataframe))
    total_batches = int(dataframe["batch_id"].nunique())

    track_counts = (
        dataframe.groupby("exam_track", observed=True)["student_id"]
        .nunique()
        .to_dict()
    )
    track_summary = " · ".join(
        f"{count} {track}" for track, count in sorted(track_counts.items())
    )

    attempted = dataframe.loc[dataframe["is_attempted"].astype(bool)]
    overall_accuracy = (
        float(attempted["is_correct"].mean() * 100) if not attempted.empty else 0.0
    )
    attempt_rate = (
        float(dataframe["is_attempted"].mean() * 100) if not dataframe.empty else 0.0
    )

    test_acc = (
        attempted.groupby("test_number", observed=True)["is_correct"]
        .mean()
        .mul(100)
        .sort_index()
    )
    delta_label = ""
    delta_tone = "neutral"
    if len(test_acc) >= 2:
        delta = float(test_acc.iloc[-1] - test_acc.iloc[0])
        arrow = "↗" if delta >= 0 else "↘"
        delta_label = f"{arrow} {abs(delta):.1f} pp"
        delta_tone = "positive" if delta >= 0 else "negative"

    page_header(
        title="Overview",
        description="Assessment intelligence across JEE and NEET coaching batches.",
        context_items=[
            ("Tracks", "JEE · NEET"),
            ("Assessments", f"{total_tests} diagnostic tests"),
        ],
    )

    columns = st.columns(4)

    with columns[0]:
        metric_card(
            label="Total Students",
            value=f"{total_students:,}",
            description=track_summary or "Enrolled cohort",
            icon="users",
        )

    with columns[1]:
        metric_card(
            label="Diagnostic Tests",
            value=f"{total_tests:,}",
            description="90 questions per assessment",
            icon="clipboard",
        )

    with columns[2]:
        metric_card(
            label="Question Records",
            value=f"{total_records:,}",
            description=f"{attempt_rate:.1f}% overall attempt rate",
            icon="layers",
        )

    with columns[3]:
        metric_card(
            label="Attempt Accuracy",
            value=f"{overall_accuracy:.1f}%",
            description=f"Across {total_batches} active batches",
            icon="target",
            delta=delta_label,
            delta_tone=delta_tone,
        )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            card_header("Assessment Accuracy Trend", meta=f"Tests 1–{total_tests}")
            st.plotly_chart(
                _build_track_trend_chart(dataframe),
                use_container_width=True,
                key="overview_track_trend",
            )

    with right:
        with st.container(border=True):
            card_header("Batch Accuracy Comparison", meta=f"{total_batches} batches")
            st.plotly_chart(
                _build_batch_accuracy_chart(dataframe),
                use_container_width=True,
                key="overview_batch_accuracy",
            )

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    left_nav, right_nav = st.columns(2)

    with left_nav:
        with st.container(border=True):
            card_header("Student Intelligence", meta="Individual diagnostics")
            st.caption(
                "Test-wise trends, subject/chapter strengths, Error DNA hypotheses, "
                "Time-Confidence quadrants, readiness index, and a 48-hour study plan."
            )
            st.button(
                "Open Student Intelligence",
                key="overview_go_student",
                type="primary",
                on_click=_navigate_to,
                args=("Student Intelligence",),
            )

    with right_nav:
        with st.container(border=True):
            card_header("Teacher Intelligence", meta="Cohort & batch view")
            st.caption(
                "Track-level student comparison, chapter miss-rate heatmap, "
                "re-teaching priorities, and students flagged for faculty review."
            )
            st.button(
                "Open Teacher Intelligence",
                key="overview_go_teacher",
                on_click=_navigate_to,
                args=("Teacher Intelligence",),
            )

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        card_header("Dataset Coverage", meta="By exam track and batch")

        coverage = (
            dataframe.groupby(["exam_track", "batch_id"], observed=True)
            .agg(
                Students=("student_id", "nunique"),
                Assessments=("test_id", "nunique"),
                Records=("attempt_uid", "count"),
                Attempt_Rate=("is_attempted", lambda s: round(float(s.mean() * 100), 1)),
            )
            .reset_index()
            .rename(
                columns={
                    "exam_track": "Exam Track",
                    "batch_id": "Batch",
                    "Attempt_Rate": "Attempt Rate (%)",
                }
            )
        )

        st.dataframe(
            coverage,
            use_container_width=True,
            hide_index=True,
        )

    status_banner(
        title="Synthetic Prototype Notice",
        description=(
            "This prototype uses synthetic assessment data. Diagnostic patterns and "
            "readiness indicators are heuristic aids, not confirmed student diagnoses."
        ),
        status="neutral",
    )
