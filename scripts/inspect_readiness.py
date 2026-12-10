
"""Inspect readiness scores for JEE and NEET students."""

import json

from src.data.processed_store import load_processed_attempts
from src.intelligence.readiness import ReadinessEngine


def main() -> int:

    dataframe = load_processed_attempts()
    engine = ReadinessEngine()

    for track in ("JEE", "NEET"):

        student_id = sorted(
            dataframe.loc[
                dataframe["exam_track"].eq(track),
                "student_id",
            ].unique()
        )[0]

        result = engine.calculate(
            dataframe,
            student_id,
        )

        print("\n" + "=" * 60)
        print(track, "STUDENT:", student_id)

        print(
            json.dumps(
                result.to_dict(),
                indent=2,
                allow_nan=False,
            )
        )

        assert result.assessments_used == (3, 4, 5)
        assert result.total_questions == 270

        assert result.readiness_score is not None
        assert 0 <= result.readiness_score <= 100

        historical = engine.calculate(
            dataframe,
            student_id,
            through_test_number=2,
        )

        assert historical.assessments_used == (1, 2)

        first_test = engine.calculate(
            dataframe,
            student_id,
            through_test_number=1,
        )

        assert first_test.readiness_score is None

    print("\nREADINESS VERIFICATION PASSED")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
