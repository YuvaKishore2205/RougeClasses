"""Teacher dashboard selection controls."""

import streamlit as st


def render_teacher_filters(service) -> dict:

    columns = st.columns(3)

    with columns[0]:

        track = st.selectbox(
            "Exam track",
            ["JEE", "NEET"],
            key="teacher_track",
        )

    batches = service.list_batches(track)

    with columns[1]:

        batch = st.selectbox(
            "Batch",
            ["All batches", *batches],
            key=f"teacher_batch_{track}",
        )

    batch_id = (
        None if batch == "All batches"
        else batch
    )

    tests = service.get_available_tests(
        track,
        batch_id,
    )

    with columns[2]:

        cutoff = st.selectbox(
            "Through assessment",
            tests,
            index=len(tests) - 1,
            format_func=lambda value: (
                f"Assessment {value}"
            ),
            key=f"teacher_cutoff_{track}_{batch}",
        )

    return {
        "exam_track": track,
        "batch_id": batch_id,
        "through_test_number": cutoff,
    }