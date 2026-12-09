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
| `attempt_uid` | identity | string | No | No | Unique internal attempt identifier. |
| `student_name` | context | string | No | No | Student display name. |
| `batch_id` | context | string | No | No | Student batch identifier. |
| `baseline_level` | context | string | No | No | Initial student baseline category. |
| `enrollment_month` | context | string | No | No | Student enrollment month. |
| `test_type` | context | string | No | No | Assessment type. |
| `test_number` | context | Int64 | No | No | Sequential assessment number. |
| `questions_in_test` | context | Int64 | No | No | Number of questions in the assessment. |
| `is_attempted` | response | boolean | No | No | Whether a response was attempted. |
| `is_incorrect` | response | boolean | No | No | Whether the response was incorrect. |
| `marks_lost` | scoring | Float64 | No | No | Maximum marks minus awarded marks. |
| `score_fraction` | scoring | Float64 | No | No | Awarded marks divided by maximum marks. |
| `expected_time_seconds` | timing | Float64 | No | No | Difficulty-adjusted expected response time. |
| `time_ratio` | timing | Float64 | No | No | Recorded time divided by expected time. |
| `is_fast` | timing | boolean | Yes | No | Attempted response with time ratio <= 1. |
| `is_slow` | timing | boolean | Yes | No | Attempted response with time ratio > 1. |
| `is_unusually_fast` | timing | boolean | Yes | No | Attempted response with time ratio <= 0.5. |
| `is_unusually_slow` | timing | boolean | Yes | No | Attempted response with time ratio >= 1.5. |
| `position_fraction` | position | Float64 | No | No | Question order divided by assessment size. |
| `position_band` | position | string | No | No | Early, middle or late assessment position. |
| `cumulative_time_seconds` | position | Float64 | No | No | Cumulative recorded time in question order. |
| `prior_topic_questions` | history | Int64 | No | Yes | Previous topic question exposure. |
| `prior_topic_attempted` | history | Int64 | No | Yes | Previously attempted topic questions. |
| `prior_topic_correct` | history | Int64 | No | Yes | Previous correct topic responses. |
| `prior_topic_incorrect` | history | Int64 | No | Yes | Previous incorrect topic responses. |
| `prior_topic_skipped` | history | Int64 | No | Yes | Previous skipped topic questions. |
| `prior_topic_accuracy` | history | Float64 | Yes | Yes | Previous correct responses divided by attempts. |
| `prior_topic_miss_rate` | history | Float64 | Yes | Yes | Previous incorrect and skipped question rate. |
| `prior_topic_tests` | history | Int64 | No | Yes | Previous tests containing the topic. |
| `prior_subject_questions` | history | Int64 | No | Yes | Previous subject question exposure. |
| `prior_subject_accuracy` | history | Float64 | Yes | Yes | Previous subject accuracy. |
| `prior_test_count` | history | Int64 | No | Yes | Number of previously completed assessments. |
| `prior_mean_score_fraction` | history | Float64 | Yes | Yes | Mean normalized previous assessment score. |
| `has_topic_history` | evidence | boolean | No | Yes | Whether previous topic exposure exists. |
| `has_sufficient_topic_history` | evidence | boolean | No | Yes | Whether minimum historical evidence is available. |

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
