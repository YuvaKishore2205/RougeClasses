# RougeClasses — Data Dictionary

## 1. Raw Dataset

### students.csv

| Column | Description |
|---|---|
| student_id | Student identifier |
| student_name | Synthetic student name |
| exam_track | JEE or NEET |
| batch_id | Assigned coaching batch |
| enrollment_month | Enrollment period |
| baseline_level | Initial academic performance category |

### tests.csv

| Column | Description |
|---|---|
| test_id | Assessment session identifier |
| student_id | Associated student |
| exam_track | Examination track |
| test_number | Chronological assessment number |
| test_date | Assessment date |
| test_type | Assessment category |
| questions_in_test | Expected question count |
| note | Additional assessment information |

### questions.csv

| Column | Description |
|---|---|
| question_id | Source question identifier; not unique in supplied data |
| exam_track | Examination track |
| subject | Academic subject |
| chapter | Chapter name |
| topic | Topic name |
| difficulty | Easy, medium or hard |
| max_marks | Maximum question marks |
| negative_marks | Incorrect-response penalty magnitude |
| expected_time_seconds | Reference question duration |
| question_text | Synthetic question content |
| options | Available response options |
| correct_option | Recorded correct answer |

### attempts.csv

| Column | Description |
|---|---|
| attempt_id | Source attempt identifier; not unique per question |
| test_id | Assessment session identifier |
| student_id | Associated student |
| exam_track | Examination track |
| test_date | Assessment date |
| question_order | Question position in the assessment |
| question_id | Source question identifier |
| subject | Academic subject |
| chapter | Academic chapter |
| topic | Academic topic |
| difficulty | Question difficulty |
| correct_option | Recorded correct option |
| selected_option | Student response; unavailable when skipped |
| response_status | Correct, incorrect or skipped |
| is_correct | Correct-response indicator |
| is_skipped | Skipped-response indicator |
| time_taken_seconds | Recorded response duration |
| max_marks | Maximum possible question marks |
| marks_awarded | Actual awarded marks |

## 2. Enriched Dataset

The enriched dataset preserves the 19 original attempt fields and introduces 35 additional identity, context, response, timing, position and historical fields.

### Identity and context

| Column | Description |
|---|---|
| attempt_uid | Internal composite attempt identity |
| student_name | Student name from student metadata |
| batch_id | Student batch |
| baseline_level | Initial academic category |
| enrollment_month | Enrollment period |
| test_number | Chronological assessment number |
| test_type | Assessment category |
| questions_in_test | Assessment question count |

### Response features

| Column | Description |
|---|---|
| is_attempted | Indicates a non-skipped response |
| is_incorrect | Indicates an incorrect response |
| marks_lost | Maximum marks minus awarded marks |
| score_fraction | Awarded marks divided by maximum marks |

### Timing features

| Column | Description |
|---|---|
| expected_time_seconds | Difficulty-based expected duration |
| time_ratio | Actual duration divided by expected duration |
| is_fast | Attempted response within configured fast threshold |
| is_slow | Attempted response above configured fast threshold |
| is_unusually_fast | Attempted response at or below unusually fast threshold |
| is_unusually_slow | Attempted response at or above unusually slow threshold |

### Position features

| Column | Description |
|---|---|
| position_fraction | Relative position within assessment |
| position_band | Early, middle or late assessment segment |
| cumulative_time_seconds | Accumulated assessment response duration |

### Historical features

| Column | Description |
|---|---|
| prior_topic_questions | Earlier questions from the same topic |
| prior_topic_attempted | Earlier attempted topic questions |
| prior_topic_correct | Earlier correct topic responses |
| prior_topic_incorrect | Earlier incorrect topic responses |
| prior_topic_skipped | Earlier skipped topic questions |
| prior_topic_accuracy | Earlier topic accuracy |
| prior_topic_miss_rate | Earlier topic miss rate |
| prior_topic_tests | Earlier assessments containing the topic |
| prior_subject_questions | Earlier questions from the same subject |
| prior_subject_accuracy | Earlier subject accuracy |
| prior_test_count | Number of earlier assessments |
| prior_mean_score_fraction | Mean earlier assessment score fraction |
| has_topic_history | Indicates available earlier topic records |
| has_sufficient_topic_history | Indicates configured historical evidence requirements are met |

Historical accuracy and miss-rate features use fractional values between 0 and 1. Report-level percentage metrics are expressed on a 0–100 scale.

## 3. Derived Intelligence Outputs

### Error DNA

| Field | Description |
|---|---|
| error_category | Primary supported hypothesis or insufficient evidence |
| error_label | Human-readable category |
| error_confidence_score | Heuristic evidence score |
| error_confidence_level | Evidence strength category |
| error_evidence_status | Classification evidence status |
| error_explanation | Human-readable supporting explanation |
| alternative_error_category | Competing hypothesis when available |
| alternative_error_score | Competing hypothesis evidence score |
| error_hypotheses_json | Structured evidence for evaluated hypotheses |

### Time-Confidence

| Field | Description |
|---|---|
| time_confidence_quadrant | Timing and correctness classification |
| quadrant_label | Human-readable quadrant |
| quadrant_interpretation | Behavioral interpretation |

### Readiness

| Field | Description |
|---|---|
| readiness_score | Weighted internal readiness index |
| readiness_band | Descriptive readiness category |
| evidence_status | Availability and sufficiency of evidence |
| assessments_used | Assessment numbers included in calculation |
| components | Individual weighted readiness components |

### Learning priorities

| Field | Description |
|---|---|
| priority_rank | Position among eligible learning priorities |
| priority_score | Weighted topic priority score |
| recurrence_rate | Percentage of observed topic assessments meeting poor-performance threshold |
| marks_lost_share | Percentage of student marks lost associated with the topic |
| priority_reason | Evidence-backed prioritization explanation |

### Teacher intelligence

| Field | Description |
|---|---|
| batch_percentile | Descriptive relative score position within selected cohort |
| affected_students | Eligible students meeting chapter miss-rate threshold |
| affected_student_percentage | Percentage of eligible chapter students affected |
| reteaching_recommended | Indicates configured reteaching criteria are met |
| attention_status | Faculty review, routine monitoring or insufficient evidence |
| attention_reason | Evidence supporting the attention status |

## 4. Missing Values

Missing evidence is not automatically converted into zero.

Undefined ratios and unavailable metrics remain missing and are represented as null in JSON reports.

Skipped questions are distinct from attempted incorrect responses.

## 5. Identity and Relationships

- Students are associated with assessment sessions using student_id.
- Assessment sessions are associated with attempt records using test_id.
- Individual attempt records use the composite identity of test_id and question_order.
- Direct question_id joins are unsafe with the supplied dataset.

## 6. Data Storage

Raw data is preserved in data/raw/.

Processed features and generated validation artifacts are stored in data/processed/.

Generated intelligence reports are stored in sample_outputs/.

Supplied datasets and derived student-level reports should not be published without authorization.