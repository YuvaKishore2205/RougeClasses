"""Shared Streamlit application state."""

import streamlit as st


DEFAULT_STATE = {
    "active_page": "Overview",
    "selected_track": "JEE",
    "selected_student": None,
    "selected_test_number": None,
    "daily_study_minutes": 180,
}


def initialize_state() -> None:

    for key, value in DEFAULT_STATE.items():

        if key not in st.session_state:
            st.session_state[key] = value


def get_state(key: str):

    return st.session_state.get(key)


def set_state(key: str, value) -> None:

    st.session_state[key] = value


def reset_student_selection() -> None:

    st.session_state["selected_student"] = None
    st.session_state["selected_test_number"] = None