"""Streamlit application smoke tests."""

from pathlib import Path

import pytest

from streamlit.testing.v1 import AppTest


APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "app.py"
)


@pytest.fixture
def application():

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=180,
    )

    app.run()

    assert len(app.exception) == 0

    return app


def select_page(application, page):

    navigation = next(
        radio
        for radio in application.sidebar.radio
        if page in radio.options
    )

    navigation.set_value(page)

    application.run()

    return application


def assert_page_healthy(application):

    assert len(application.exception) == 0, [
        str(exception)
        for exception in application.exception
    ]

    messages = [
        str(element.value)
        for element in application.error
    ]

    assert not any(
        "dashboard could not be generated" in message.lower()
        for message in messages
    ), messages

    assert not any(
        "required dataset file is missing" in message.lower()
        for message in messages
    ), messages


def test_application_startup(application):

    assert_page_healthy(application)

    assert len(application.sidebar.radio) > 0


@pytest.mark.parametrize(
    "page",
    [
        "Overview",
        "Student Intelligence",
        "Teacher Intelligence",
        "Data Quality",
        "Methodology",
    ],
)
def test_navigation(application, page):

    select_page(application, page)

    assert_page_healthy(application)


def test_student_dashboard_metrics(application):

    select_page(
        application,
        "Student Intelligence",
    )

    assert_page_healthy(application)

    assert len(application.metric) > 0


def test_teacher_dashboard_metrics(application):

    select_page(
        application,
        "Teacher Intelligence",
    )

    assert_page_healthy(application)

    assert len(application.metric) > 0