# RougeClasses — Assumptions, Limitations and Next Data Needed

## 1. Purpose

This document describes the assumptions and evidence limitations of the Student Performance Intelligence Engine.

The prototype is designed to provide transparent educational decision support, not definitive psychological or academic diagnoses.

## 2. Dataset Assumptions

- The supplied records are fully synthetic.
- The recorded response status and awarded marks are used as the available assessment evidence.
- Assessment numbers represent the intended chronological sequence.
- Academic metadata in attempt records is used when reliable question-level joins are unavailable.
- Difficulty categories provide approximate timing expectations.
- The dataset is not an official JEE or NEET examination-format representation.

## 3. Data Quality Limitations

### Duplicate question identifiers

Question identifiers are not unique in the supplied question metadata.

This prevents reliable question-level joins and independent verification of all question-specific answer keys.

Mitigation: use attempt-level academic metadata and verified difficulty-based timing references.

### Duplicate attempt identifiers

The source attempt identifier does not uniquely identify individual question responses.

Mitigation: construct a composite internal identity from test_id and question_order.

### Source preservation

Raw files are preserved without destructive corrections.

The application reports these source defects and explicitly documents why analytics can proceed with limitations.

## 4. Error DNA Limitations

Error DNA categories are inferred from response outcomes, timing and historical performance.

These signals cannot establish the actual reason a student answered incorrectly.

| Category | Available evidence | Limitation |
|---|---|---|
| Conceptual gap | Repeated errors and weak historical performance | No direct explanation of student understanding |
| Procedural slip | Strong historical performance and current errors | No intermediate calculation or solution steps |
| Time pressure | Late position and elevated cumulative timing | No direct observation of perceived pressure |
| Careless or misread | Unusually fast errors with stronger historical evidence | No evidence of what the student actually read |
| Trick or pattern blindness | Insufficient verified pattern metadata | Cannot be reliably inferred |
| Prerequisite missing | Insufficient prerequisite mappings | Cannot be reliably inferred |

The engine uses insufficient evidence when the available signals do not support a sufficiently distinct hypothesis.

Evidence scores are not probabilities of actual error causes.

## 5. Timing Limitations

Expected response times are based on difficulty categories.

Individual question complexity, reading requirements and solution strategies may differ.

Fast responses may indicate efficient understanding, guessing or incomplete reasoning.

Slow responses may indicate careful reasoning, uncertainty or distraction.

The Time-Confidence Matrix is therefore a behavioral proxy rather than a direct confidence measurement.

## 6. Readiness Limitations

The readiness index is a manually weighted heuristic.

Its components are not necessarily statistically independent.

The index has not been calibrated against actual JEE or NEET outcomes.

It must not be interpreted as:

- An examination rank.
- An official percentile.
- A qualification probability.
- A guarantee of future performance.

## 7. Recommendation Limitations

Recommendations are generated using deterministic rules and available assessment evidence.

The engine does not measure whether a recommended intervention has actually improved learning.

Practice targets and success criteria are suggested educational goals.

The application does not generate or supply a verified question bank for all recommended practice activities.

## 8. Teacher Intelligence Limitations

Student comparisons are restricted to the same examination track.

However, assessments may still differ in question composition and difficulty.

Cohort percentiles are descriptive and are not equivalent to official examination percentiles.

Faculty attention flags and reteaching priorities are screening heuristics that require teacher review.

## 9. Statistical and Testing Limitations

- The dataset contains only 50 synthetic students.
- Five assessments provide limited longitudinal evidence.
- Automated tests validate implementation behavior, not educational validity.
- No faculty-labelled ground truth is available for Error DNA.
- No independent examination outcomes are available for readiness calibration.
- Local benchmarks do not establish production scalability.

## 10. Next Data Needed

| Additional data | Purpose |
|---|---|
| Unique question identifiers | Reliable question-level joins |
| Unique attempt identifiers | Accurate response tracking |
| Verified question text and answer keys | Independent answer verification |
| Student solution steps | Distinguish conceptual and procedural errors |
| Student reasoning explanations | Validate learning hypotheses |
| Self-reported confidence | Validate timing-confidence relationships |
| Question-pattern labels | Investigate trick or pattern blindness |
| Prerequisite concept mappings | Identify missing prerequisite knowledge |
| Faculty-reviewed error labels | Evaluate and calibrate Error DNA |
| Question-level difficulty calibration | Improve timing and student comparisons |
| Actual examination outcomes | Calibrate readiness |
| Intervention follow-up assessments | Measure recommendation effectiveness |
| Larger longitudinal datasets | Evaluate robustness and generalization |

## 11. Responsible Usage

The engine should be used as an educational decision-support prototype.

Students should not be labelled permanently based on heuristic indicators.

Faculty should review the underlying evidence before applying interventions.

Any future production deployment should include appropriate privacy, authentication, access control and data governance mechanisms.

## 12. External Tools and Development Assistance

The project uses open-source Python libraries for data processing, visualization, application development and testing.

The runtime intelligence engine does not use an external LLM or hosted prediction API.

Generative AI assistance was used during development for implementation guidance, code drafting, debugging, test design and documentation.

The candidate is responsible for reviewing the implementation, verifying local execution, understanding the analytical decisions and accurately communicating the extent of assistance in accordance with the assessment instructions.