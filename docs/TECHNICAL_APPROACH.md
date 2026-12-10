# RougeClasses — Technical Approach

## 1. Project Overview

RougeClasses Intelligence is a Student Performance Intelligence Engine designed to transform question-level assessment records into explainable educational insights for students and coaching institute faculty.

The prototype supports JEE and NEET tracks using the supplied synthetic diagnostic assessment dataset.

Its primary objective is to move beyond marks and provide actionable, evidence-backed learning recommendations.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and analytical logic |
| Pandas | Data processing, aggregation and feature engineering |
| NumPy | Numerical operations |
| SciPy | Statistical utilities |
| Streamlit | Interactive application interface |
| Plotly | Interactive analytical visualizations |
| Matplotlib and Seaborn | Exploratory data analysis |
| Pytest | Automated testing |
| Ruff | Static code quality checks |
| Git | Version control |

The intelligence engine uses deterministic statistical calculations and configurable heuristic rules. It does not depend on a trained machine learning model, external LLM or paid inference API.

## 3. Dataset Overview

The supplied dataset contains:

- 50 synthetic students.
- 25 JEE and 25 NEET students.
- Four batches.
- 250 student-assessment sessions.
- 360 question metadata records.
- 22,500 question-level attempt records.

Each student has five diagnostic assessments containing 90 questions each.

The dataset is synthetic and does not represent an official examination format.

## 4. System Architecture

The application follows a modular monolithic architecture with clearly separated responsibilities.

```text
Raw CSV Files
      |
      v
Data Loading and Validation
      |
      v
Normalization and Preprocessing
      |
      v
Feature Engineering
      |
      v
Intelligence Engines
      |
      +-----------------------+
      |                       |
Student Intelligence     Batch Intelligence
      |                       |
      +-----------------------+
                  |
          Streamlit Interface
                  |
          JSON / Markdown / CSV
```

### Architectural layers

- Data layer: loading, validation, normalization and persistence.
- Feature layer: response, timing, position and historical features.
- Intelligence layer: analytical metrics, Error DNA, readiness and recommendations.
- Service layer: unified student and teacher report generation.
- Presentation layer: dashboards, visualizations and report downloads.
- Testing layer: automated verification and benchmarking.

## 5. Data Validation

The validation pipeline checks:

- Required columns and dataset structure.
- Missing and invalid values.
- Duplicate identifiers.
- Referential integrity.
- Student and assessment context consistency.
- Response and scoring consistency.
- Timing values.
- Assessment record counts.
- Unsafe join relationships.

### Source identifier defects

The supplied question metadata contains repeated question identifiers. Attempt identifiers are also not unique at the question-record level.

Consequently, joining attempts directly to question metadata using question_id would produce incorrect record multiplication.

The implementation preserves the raw dataset and constructs an internal attempt identity using test_id and question_order.

Academic metadata already available in the attempt records is retained. Difficulty-based expected times are obtained from the verified reference mapping.

The source validation failure remains visible in the Data Quality dashboard. Analytics proceed with documented limitations rather than silently treating the source as fully valid.

## 6. Feature Engineering

The enriched dataset contains response, timing, position, student context and historical performance fields.

### Response features

- Attempted and incorrect indicators.
- Marks lost.
- Score fraction.

### Timing features

- Expected question duration.
- Actual-to-expected time ratio.
- Fast and slow response indicators.
- Unusually fast and unusually slow response indicators.

### Position features

- Relative question position.
- Early, middle and late assessment segments.
- Cumulative elapsed time.

### Historical features

- Prior topic accuracy.
- Prior topic miss rate.
- Prior topic question counts.
- Prior topic assessment counts.
- Prior subject accuracy.
- Previous assessment performance.

Historical features use strictly earlier assessments to prevent future-data leakage.

## 7. Performance Intelligence

The performance engine calculates:

- Total questions.
- Attempted, correct, incorrect and skipped questions.
- Score and maximum possible score.
- Accuracy.
- Attempt rate.
- Miss rate.
- Marks lost.
- Timing statistics.

### Core formulas

Accuracy = Correct / Attempted × 100

Attempt rate = Attempted / Total questions × 100

Miss rate = (Incorrect + Skipped) / Total questions × 100

Score percentage = Marks awarded / Maximum possible marks × 100

Negative scores are preserved.

Undefined metrics, such as accuracy when no questions were attempted, are represented as unavailable rather than zero.

Performance is aggregated by subject, chapter, topic, difficulty and assessment.

## 8. Trend and Academic Diagnostics

Assessment trends summarize changes in score percentage, accuracy and attempt coverage.

Trend direction is determined using configurable slope thresholds and minimum evidence requirements.

Academic strengths and weaknesses are identified using accuracy, miss rate, attempt coverage and question-count thresholds.

Insufficiently observed academic areas are not presented as confirmed strengths or weaknesses.

## 9. Error DNA Engine

Error DNA generates explainable hypotheses about missed questions.

Supported categories are:

- Conceptual gap.
- Procedural slip.
- Time pressure.
- Careless or misread response.

Each category uses explicit evidence signals and eligibility conditions.

Signals may include:

- Historical topic accuracy.
- Repeated prior errors.
- Relative response time.
- Question difficulty.
- Assessment position.
- Cumulative timing patterns.

Weighted evidence scores are calculated for eligible hypotheses. A minimum score and separation from competing hypotheses are required before assigning a supported category.

When evidence is weak or ambiguous, the engine returns insufficient evidence.

Trick or pattern blindness and missing prerequisites require additional information and are not assigned as confirmed categories.

Error DNA scores are heuristic evidence scores, not calibrated probabilities.

## 10. Time-Confidence Matrix

The time ratio is calculated as:

Time ratio = Actual response time / Expected response time

Expected durations:

| Difficulty | Expected duration |
|---|---:|
| Easy | 45 seconds |
| Medium | 75 seconds |
| Hard | 110 seconds |

Attempted questions with valid timing are classified into:

- Fast and correct.
- Slow and correct.
- Fast and incorrect.
- Slow and incorrect.

A time ratio at or below 1.0 is considered fast under the default configuration.

Skipped questions and unavailable timing evidence are reported separately.

The matrix describes observable timing and correctness patterns. It does not directly measure psychological confidence.

## 11. Readiness Index

The readiness index combines recent performance indicators using configurable weights.

| Component | Default weight |
|---|---:|
| Score achievement | 45% |
| Accuracy | 30% |
| Attempt coverage | 15% |
| Timing efficiency | 10% |

The weighted index ranges from 0 to 100.

The default calculation uses up to three recent assessments and requires at least two assessments and sufficient question records.

Negative score achievement is clipped to zero only for the readiness calculation; the original assessment score remains unchanged.

Readiness is an internal educational heuristic. It is not a predicted JEE or NEET rank, qualification probability or calibrated examination outcome.

## 12. Learning Priorities

Topics are prioritized using:

- Miss rate: 45%.
- Share of marks lost: 30%.
- Recurrence of poor performance: 25%.

Minimum evidence and miss-rate requirements are applied before ranking.

The engine returns up to three eligible priorities rather than forcing recommendations when evidence is insufficient.

## 13. Personalized Recommendations

Recommendations combine topic-level performance evidence with supported Error DNA patterns.

When error evidence is insufficient, the engine recommends diagnostic practice or faculty review rather than asserting an unsupported cause.

Each recommendation contains:

- Academic topic.
- Priority score.
- Supporting evidence.
- Recommended strategy.
- Specific learning actions.
- Suggested practice volume.
- Success criteria.
- Faculty review requirement.

## 14. Forty-Eight-Hour Study Plan

The study planner distributes available study time across eligible learning priorities.

The default daily active study budget is 180 minutes.

The plan includes revision, guided practice, independent practice and reassessment.

Study sessions are bounded in duration, and breaks are accounted for separately.

The plan is a suggested intervention, not a guarantee of improved outcomes.

## 15. Teacher Intelligence

Teacher intelligence provides:

- Batch performance summaries.
- Same-track student comparisons.
- Assessment trends.
- Chapter accuracy and miss-rate heatmaps.
- Batch Error DNA distributions.
- Batch timing patterns.
- Reteaching priorities.
- Faculty attention flags.

Reteaching priorities combine chapter miss rate and the percentage of eligible affected students.

Faculty attention flags use transparent accuracy, miss-rate and skip-rate thresholds with minimum evidence requirements.

These flags support human review rather than automated high-stakes educational decisions.

## 16. Explainability and Responsible Design

The system distinguishes between:

1. Observed facts from assessment records.
2. Derived statistical metrics.
3. Configurable heuristic indicators.
4. Unconfirmed learning hypotheses.
5. Suggested educational interventions.

The implementation deliberately avoids unsupported causal claims.

## 17. Application Interface

The Streamlit application provides five main pages:

- Overview.
- Student Intelligence.
- Teacher Intelligence.
- Data Quality.
- Methodology.

Services and generated reports are cached to reduce unnecessary recomputation.

Reports can be downloaded in JSON, Markdown and CSV formats.

## 18. Testing and Reproducibility

The project includes unit tests, dataset regression tests, edge-case tests, temporal isolation tests, service integration tests and Streamlit smoke tests.

Execution-time and Python allocation benchmarks are generated separately.

Actual test results and benchmark measurements are documented in TESTING_REPORT.md.

## 19. Future Development

Potential improvements include:

- Corrected unique source identifiers.
- Faculty-labelled error causes.
- Student reasoning and solution-step collection.
- Verified prerequisite relationships.
- Difficulty calibration.
- Readiness calibration using real outcomes.
- Intervention effectiveness measurement.
- Database-backed persistence.
- Production authentication and access controls.

These improvements require additional evidence and are outside the current prototype scope.