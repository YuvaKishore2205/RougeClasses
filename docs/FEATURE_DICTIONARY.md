# RougeClasses — Feature Dictionary

Feature schema version: 1.0.0

## Overview

- Original columns: 19
- Engineered columns: 35
- Total planned columns: 54

The feature registry defines the planned intelligence-ready dataset contract.

## Engineered Features

| Feature | Group | Data type | Nullable | Historical | Description |
|---|---|---|---|---|---|
| `attempt_uid` | identity | string | No | No | Unique internal composite attempt identifier. |
| `student_name` | context | string | No | No | Student display name from the student table. |
| `batch_id` | context | string | No | No | Student batch identifier. |
| `baseline_level` | context | string | No | No | Supplied student baseline category. |
| `enrollment_month` | context | string | No | No | Supplied enrollment month. |
| `test_number` | context | Int64 | No | No | Assessment sequence number. |
| `test_type` | context | string | No | No | Supplied assessment type. |
| `questions_in_test` | context | Int64 | No | No | Declared number of questions in the test. |
| `is_attempted` | response | boolean | No | No | Whether a response was attempted. |
| `is_incorrect` | response | boolean | No | No | Whether an attempted response was incorrect. |
| `marks_lost` | scoring | Float64 | No | No | Maximum marks minus awarded marks. |
| `score_fraction` | scoring | Float64 | No | No | Awarded marks divided by maximum marks. |
| `expected_time_seconds` | timing | Float64 | Yes | No | Verified difficulty-level timing reference. |
| `time_ratio` | timing | Float64 | Yes | No | Actual time divided by expected time. |
| `time_difference_seconds` | timing | Float64 | Yes | No | Actual time minus expected time. |
| `is_fast` | timing | boolean | Yes | No | Attempted response at or below timing threshold. |
| `is_slow` | timing | boolean | Yes | No | Attempted response above timing threshold. |
| `timing_available` | timing | boolean | No | No | Whether a valid timing comparison is available. |
| `question_position_ratio` | position | Float64 | No | No | Question order divided by test question count. |
| `test_position_band` | position | string | No | No | Early, middle or late question position. |
| `cumulative_time_seconds` | position | Float64 | Yes | No | Recorded time accumulated in question order. |
| `prior_topic_questions` | history | Int64 | No | Yes | Previous questions in the same topic. |
| `prior_topic_attempts` | history | Int64 | No | Yes | Previous attempted questions in the same topic. |
| `prior_topic_correct` | history | Int64 | No | Yes | Previous correct answers in the same topic. |
| `prior_topic_incorrect` | history | Int64 | No | Yes | Previous incorrect answers in the same topic. |
| `prior_topic_skipped` | history | Int64 | No | Yes | Previous skipped questions in the same topic. |
| `prior_topic_accuracy` | history | Float64 | Yes | Yes | Previous correct answers divided by attempts. |
| `prior_topic_mean_time_ratio` | history | Float64 | Yes | Yes | Mean timing ratio of previous valid attempts. |
| `prior_topic_tests` | history | Int64 | No | Yes | Previous tests containing the same topic. |
| `prior_chapter_attempts` | history | Int64 | No | Yes | Previous attempted questions in the chapter. |
| `prior_chapter_accuracy` | history | Float64 | Yes | Yes | Previous chapter accuracy. |
| `prior_subject_attempts` | history | Int64 | No | Yes | Previous attempted questions in the subject. |
| `prior_subject_accuracy` | history | Float64 | Yes | Yes | Previous subject accuracy. |
| `has_topic_history` | evidence | boolean | No | Yes | Whether previous topic observations exist. |
| `has_sufficient_topic_history` | evidence | boolean | No | Yes | Whether minimum topic evidence thresholds are met. |

## Historical Feature Policy

Historical features must use previous tests only.

Current-test and future-test responses must not enter prior-history calculations.

Historical accuracy is undefined when the previous attempted-question count is zero.

Accuracy features use fractions between zero and one rather than percentages.

## Timing Policy

Expected times come from verified difficulty references.

Timing ratios are behavioural proxies, not direct confidence measurements.

Skipped responses do not receive fast or slow attempt classifications.

## Identity Policy

Original attempt and question identifiers are preserved for traceability.

The internal attempt identity is derived from the validated test ID and question order.

Direct question-ID joins are prohibited for the supplied dataset.

## Evidence Limitations

Evidence thresholds are configurable heuristics.

Feature values do not establish psychological states or confirmed learning diagnoses.

## Implementation Status

This document describes the feature contract. Feature calculation is implemented in subsequent preprocessing stages.
