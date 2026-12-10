"""Benchmark intelligence engine execution and memory."""

import gc
import json
import platform
import statistics
import time
import tracemalloc

from datetime import datetime, timezone

import pandas as pd

from src.config import PROCESSED_DATA_DIR

from src.data.loader import load_all_datasets

from src.data.preprocessor import (
    build_intelligence_dataset,
)

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_dna import (
    classify_error_dna,
)

from src.services.intelligence_service import (
    StudentIntelligenceService,
)

from src.services.batch_service import (
    BatchIntelligenceService,
)

from src.services.student_export import (
    export_student_json,
    export_student_markdown,
)

from src.services.batch_export import (
    export_batch_json,
    export_batch_markdown,
)


def benchmark_operation(
    name,
    operation,
    repetitions=3,
):

    if repetitions < 1:
        raise ValueError(
            "Repetitions must be at least one."
        )

    # Warm-up execution.
    operation()

    durations = []

    for _ in range(repetitions):

        gc.collect()

        start = time.perf_counter()

        result = operation()

        duration = time.perf_counter() - start

        durations.append(duration)

        del result

    return {
        "operation": name,
        "repetitions": repetitions,
        "minimum_seconds": round(min(durations), 4),
        "maximum_seconds": round(max(durations), 4),
        "mean_seconds": round(
            statistics.mean(durations),
            4,
        ),
        "median_seconds": round(
            statistics.median(durations),
            4,
        ),
    }


def benchmark_memory(name, operation):

    gc.collect()

    tracemalloc.start()

    try:

        result = operation()

        current, peak = (
            tracemalloc.get_traced_memory()
        )

        del result

    finally:

        tracemalloc.stop()

    return {
        "operation": name,
        "current_python_memory_mib": round(
            current / 1024**2,
            2,
        ),
        "peak_python_memory_mib": round(
            peak / 1024**2,
            2,
        ),
    }


def run_benchmarks():

    dataframe = load_processed_attempts()

    raw = load_all_datasets()

    student_service = StudentIntelligenceService(
        dataframe
    )

    batch_service = BatchIntelligenceService(
        dataframe
    )

    jee_student = dataframe.loc[
        dataframe["exam_track"].eq("JEE"),
        "student_id",
    ].iloc[0]

    neet_student = dataframe.loc[
        dataframe["exam_track"].eq("NEET"),
        "student_id",
    ].iloc[0]

    student_report = student_service.generate_report(
        jee_student
    )

    batch_report = batch_service.generate_report(
        "JEE",
        "JEE-2027-A",
        5,
    )

    operations = [
        (
            "Processed dataset loading",
            load_processed_attempts,
        ),
        (
            "Complete preprocessing",
            lambda: build_intelligence_dataset(raw.copy()),
        ),
        (
            "Full dataset Error DNA",
            lambda: classify_error_dna(dataframe),
        ),
        (
            "JEE student report",
            lambda: student_service.generate_report(
                jee_student
            ),
        ),
        (
            "NEET student report",
            lambda: student_service.generate_report(
                neet_student
            ),
        ),
        (
            "JEE-2027-A batch report",
            lambda: batch_service.generate_report(
                "JEE", "JEE-2027-A", 5
            ),
        ),
        (
            "Complete JEE track report",
            lambda: batch_service.generate_report(
                "JEE"
            ),
        ),
        (
            "Student JSON export",
            lambda: export_student_json(student_report),
        ),
        (
            "Student Markdown export",
            lambda: export_student_markdown(
                student_report
            ),
        ),
        (
            "Batch JSON export",
            lambda: export_batch_json(batch_report),
        ),
        (
            "Batch Markdown export",
            lambda: export_batch_markdown(batch_report),
        ),
    ]

    timings = []

    for name, operation in operations:

        print(f"\nBenchmarking: {name}", flush=True)

        result = benchmark_operation(
            name,
            operation,
        )

        timings.append(result)

        print(
            f"Median: {result['median_seconds']} seconds"
        )

    memory = [
        benchmark_memory(
            "Student report",
            lambda: student_service.generate_report(
                jee_student
            ),
        ),
        benchmark_memory(
            "Batch report",
            lambda: batch_service.generate_report(
                "JEE", "JEE-2027-A", 5
            ),
        ),
    ]

    report = {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "processor": platform.processor(),
            "pandas": pd.__version__,
        },

        "dataset": {
            "students": int(
                dataframe["student_id"].nunique()
            ),
            "records": len(dataframe),
            "columns": len(dataframe.columns),
            "dataframe_memory_mib": round(
                dataframe.memory_usage(
                    deep=True
                ).sum() / 1024**2,
                2,
            ),
        },

        "timings": timings,

        "memory": memory,

        "limitations": [
            "Measurements depend on local hardware.",
            "Timing measurements use warmed operations.",
            "Streamlit cache hits are not measured.",
            "Memory measurements track Python allocations, "
            "not complete process memory.",
            "Three repetitions provide a small sample.",
            "Results do not establish production scalability.",
        ],
    }

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = (
        PROCESSED_DATA_DIR / "benchmark_report.json"
    )

    destination.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\nBENCHMARK SUMMARY")

    print(
        pd.DataFrame(timings).to_string(
            index=False
        )
    )

    print("\nMEMORY SUMMARY")

    print(
        pd.DataFrame(memory).to_string(
            index=False
        )
    )

    print(f"\nReport saved: {destination}")

    return report


if __name__ == "__main__":

    run_benchmarks()