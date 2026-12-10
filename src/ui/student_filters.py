"""Student intelligence dashboard filters."""

import streamlit as st


def render_student_filters(service) -> dict | None:

    columns = st.columns([1, 1.5, 2, 1.5])

    with columns[0]:

        track = st.selectbox(
            "Exam track",
            ["JEE", "NEET"],
            key="student_track_filter",
        )

    students = service.list_students(
        exam_track=track
    )

    if students.empty:
        st.warning("No students available.")
        return None

    batches = sorted(
        students["batch_id"].unique().tolist()
    )

    with columns[1]:

        batch = st.selectbox(
            "Batch",
            ["All batches", *batches],
            key=f"student_batch_{track}",
        )

    if batch != "All batches":

        students = students.loc[
            students["batch_id"].eq(batch)
        ]

    labels = {
        str(row.student_id): (
            f"{row.student_name} ({row.student_id})"
        )
        for row in students.itertuples(index=False)
    }

    if not labels:
        st.warning("No matching students.")
        return None

    with columns[2]:

        student_id = st.selectbox(
            "Student",
            options=list(labels),
            format_func=lambda value: labels[value],
            key=f"student_selection_{track}_{batch}",
        )

    tests = service.get_available_tests(student_id)

    test_numbers = sorted(
        int(value)
        for value in tests["test_number"].unique()
    )

    if not test_numbers:
        st.warning("No assessments available.")
        return None

    with columns[3]:

        cutoff = st.selectbox(
            "Through assessment",
            options=test_numbers,
            index=len(test_numbers) - 1,
            format_func=lambda value: f"Assessment {value}",
            key=f"student_cutoff_{student_id}",
        )

    with st.expander("Study plan preferences"):

        daily_minutes = st.slider(
            "Available study minutes per day",
            min_value=90,
            max_value=360,
            value=180,
            step=15,
            key="student_daily_minutes",
        )

        st.caption(
            "Active study time only. Breaks are additional."
        )

    return {
        "exam_track": track,
        "batch_id": batch,
        "student_id": student_id,
        "through_test_number": cutoff,
        "daily_study_minutes": daily_minutes,
    }