"""RougeClasses Student Performance Intelligence Engine.

Phase 1: Application and environment smoke test.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.ui.styling import apply_styles
from src.ui.theme import COLORS, FONTS

# --------------------------------------------------
# Application configuration
# --------------------------------------------------

st.set_page_config(
    page_title="RougeClasses Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_styles()

BASE_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

REQUIRED_FILES = [
    "students.csv",
    "tests.csv",
    "questions.csv",
    "attempts.csv",
]


# --------------------------------------------------
# Dataset inspection
# --------------------------------------------------


@st.cache_data(show_spinner=False)
def inspect_datasets(
    directory: str,
    file_signatures: tuple,
) -> pd.DataFrame:
    """Inspect available CSV files without modifying them."""

    records = []

    for filename in REQUIRED_FILES:
        file_path = Path(directory) / filename

        record = {
            "Dataset": filename,
            "Rows": None,
            "Columns": None,
            "Status": "Missing",
        }

        if file_path.exists():
            try:
                dataframe = pd.read_csv(file_path)

                record.update(
                    {
                        "Rows": len(dataframe),
                        "Columns": len(dataframe.columns),
                        "Status": "Available",
                    }
                )

            except (
                pd.errors.ParserError,
                pd.errors.EmptyDataError,
                UnicodeDecodeError,
                OSError,
            ):
                record["Status"] = "Unreadable"

        records.append(record)

    return pd.DataFrame(records)


# Include file metadata in the cache key so changed
# datasets trigger a fresh inspection.

file_signatures = tuple(
    (
        filename,
        (RAW_DATA_DIR / filename).stat().st_mtime_ns,
        (RAW_DATA_DIR / filename).stat().st_size,
    )
    if (RAW_DATA_DIR / filename).exists()
    else (filename, None, None)
    for filename in REQUIRED_FILES
)

inventory = inspect_datasets(
    str(RAW_DATA_DIR),
    file_signatures,
)


# --------------------------------------------------
# Sidebar navigation
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div style="padding: 12px 0 20px 0;">
            <h2 style="color: #F7F7F2; margin: 0;">
                RougeClasses
            </h2>
            <p style="color: #B8C0C5; font-size: 13px;">
                Academic Intelligence Workspace
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Workspace")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Student Intelligence",
            "Teacher Intelligence",
            "Data Quality",
            "Methodology",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.caption("Development version 0.1.0")
    st.caption("Phase 1 · Environment setup")


# --------------------------------------------------
# Overview
# --------------------------------------------------

if page == "Overview":
    st.title("Intelligence Overview")

    st.caption(
        "Student performance analysis and evidence-backed academic interventions."
    )

    st.info(
        "Development mode: environment smoke test. "
        "Diagnostic intelligence is not implemented yet."
    )

    available = inventory[inventory["Status"] == "Available"]

    counts = available.set_index("Dataset")["Rows"]

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        ("Students", "students.csv"),
        ("Test sessions", "tests.csv"),
        ("Question records", "questions.csv"),
        ("Attempt records", "attempts.csv"),
    ]

    for column, (label, filename) in zip(
        [col1, col2, col3, col4],
        metrics,
    ):
        count = counts.get(filename)

        value = f"{int(count):,}" if pd.notna(count) else "Unavailable"

        column.metric(label, value)

    st.subheader("Dataset inventory")

    st.dataframe(
        inventory,
        use_container_width=True,
        hide_index=True,
    )

    if len(available) == len(REQUIRED_FILES):
        st.success("All four datasets are readable.")
    else:
        st.warning("Some datasets are missing or unreadable.")

    st.subheader("Development status")

    st.progress(
        1 / 11,
        text="Phase 1 of 11 — Environment setup",
    )


# --------------------------------------------------
# Student Intelligence
# --------------------------------------------------

elif page == "Student Intelligence":
    st.title("Student Intelligence")

    st.caption(
        "Individual assessment performance, learning gaps and study recommendations."
    )

    st.info(
        "Student analytics will be implemented during the upcoming development phases."
    )


# --------------------------------------------------
# Teacher Intelligence
# --------------------------------------------------

elif page == "Teacher Intelligence":
    st.title("Teacher Intelligence")

    st.caption(
        "Batch performance, chapter-level insights "
        "and academic intervention priorities."
    )

    st.info("Teacher analytics will be implemented after the core intelligence engine.")


# --------------------------------------------------
# Data Quality
# --------------------------------------------------

elif page == "Data Quality":
    st.title("Data Quality")

    st.caption("Dataset integrity, validation and documented limitations.")

    st.dataframe(
        inventory,
        use_container_width=True,
        hide_index=True,
    )

    st.warning(
        "File availability does not establish "
        "dataset validity. Detailed validation "
        "will be implemented in Phase 2."
    )

    if not inventory.empty:
        chart_data = inventory.dropna(subset=["Rows"])

        if not chart_data.empty:
            fig = px.bar(
                chart_data,
                x="Dataset",
                y="Rows",
                text="Rows",
                title="Dataset record counts",
                color_discrete_sequence=[COLORS["deep_teal"]],
            )

            fig.update_layout(
                font_family=FONTS["primary"],
                font_color=COLORS["graphite"],
                paper_bgcolor=COLORS["surface"],
                plot_bgcolor=COLORS["surface"],
                showlegend=False,
                xaxis_title=None,
                yaxis_title="Records",
            )

            fig.update_traces(
                texttemplate="%{text:,.0f}",
                textposition="outside",
                cliponaxis=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )


# --------------------------------------------------
# Methodology
# --------------------------------------------------

elif page == "Methodology":
    st.title("Methodology")

    st.markdown(
        """
        RougeClasses is an explainable academic
        intelligence prototype.

        ### Planned analytical components

        - Data validation and preprocessing
        - Student performance analytics
        - Time-confidence analysis
        - Error DNA classification
        - Readiness assessment
        - Evidence-backed recommendations
        - Teacher and batch intelligence

        ### Analytical principles

        - Preserve original assessment data.
        - Distinguish facts from hypotheses.
        - Avoid unsupported diagnostic claims.
        - Document assumptions and limitations.
        - Generate transparent recommendations.

        ### Current status

        The development environment is being verified.
        No diagnostic models have been implemented.
        """
    )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "RougeClasses Intelligence · Synthetic assessment data · Development prototype"
)
