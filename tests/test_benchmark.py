"""Benchmark utility tests."""

import pytest

from scripts.benchmark_engine import (
    benchmark_operation,
    benchmark_memory,
)


def test_benchmark_operation():

    result = benchmark_operation(
        "sample",
        lambda: sum(range(100)),
        repetitions=3,
    )

    assert result["operation"] == "sample"

    assert result["repetitions"] == 3

    assert result["minimum_seconds"] >= 0

    assert (
        result["maximum_seconds"]
        >= result["minimum_seconds"]
    )


def test_benchmark_invalid_repetitions():

    with pytest.raises(ValueError):

        benchmark_operation(
            "invalid",
            lambda: None,
            repetitions=0,
        )


def test_benchmark_execution_count():

    calls = []

    def operation():

        calls.append(1)

    benchmark_operation(
        "count",
        operation,
        repetitions=3,
    )

    # One warm-up and three measurements.
    assert len(calls) == 4


def test_memory_benchmark():

    result = benchmark_memory(
        "memory",
        lambda: list(range(1000)),
    )

    assert result["peak_python_memory_mib"] >= 0

    assert (
        result["peak_python_memory_mib"]
        >= result["current_python_memory_mib"]
    )