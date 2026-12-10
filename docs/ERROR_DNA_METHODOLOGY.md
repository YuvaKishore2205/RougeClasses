
# Error DNA Intelligence Engine

## 1. Objective

Identify plausible learning and response-related error
patterns from question-level assessment observations.

The engine generates evidence-supported hypotheses,
not confirmed psychological or educational diagnoses.

## 2. Analytical Approach

The supplied synthetic dataset does not contain verified
error-cause labels.

Therefore, supervised error classification is not
currently defensible.

The implementation uses deterministic weighted rules,
explicit eligibility conditions and uncertainty-aware
hypothesis resolution.

## 3. Input Features

- Response status
- Question difficulty
- Difficulty-adjusted response time
- Historical topic accuracy
- Historical incorrect response counts
- Historical assessment exposure
- Historical chapter accuracy
- Relative assessment position
- Cumulative recorded timing
- Cumulative expected timing

Historical performance excludes the current assessment
and all future assessments.

## 4. Supported Error Hypotheses

### Conceptual Gap

Eligibility:

- Incorrect response
- At least five prior topic attempts
- Topic exposure across at least two prior assessments
- Historical topic accuracy at or below 40%
- At least three historical incorrect responses

Additional support:

- Unusually slow response
- Easy or medium difficulty

### Procedural Slip

Eligibility:

- Incorrect response
- Sufficient historical evidence
- Historical topic accuracy of at least 75%
- Response timing within 0.75 to 1.25 times expected time

Additional support:

- Strong historical chapter performance
- Easy or medium difficulty

### Time Pressure

Eligibility:

- Incorrect or skipped response
- Question appears in the final third of the assessment
- Cumulative timing ratio of at least 1.20

Additional support:

- Unusually fast response or skipped question
- Strong historical topic performance

This is a time-management proxy. Actual remaining
examination time is unavailable.

### Careless or Misread

Eligibility:

- Incorrect response
- Sufficient historical evidence
- Strong historical topic performance
- Response time at or below 0.50 times expected time
- Easy or medium difficulty

Additional support:

- Easy difficulty
- Strong historical chapter performance

Guessing and other explanations remain possible.

## 5. Unsupported Categories

### Trick or Pattern Blindness

Requires reliable question identity, question-pattern
annotations, distractor explanations and repeated
pattern-level assessment evidence.

### Prerequisite Missing

Requires prerequisite mappings, prerequisite mastery
measurements and targeted diagnostic questions.

Neither category is automatically assigned.

## 6. Evidence Scoring

Each hypothesis contains weighted evidence signals.

Hypothesis score = Sum of supported evidence weights.

Eligibility conditions must also be satisfied.

Scores range from zero to one.

## 7. Hypothesis Resolution

- Correct responses are marked not applicable.
- Ineligible hypotheses are excluded.
- Minimum accepted score: 0.60.
- Minimum difference between the two strongest eligible
  hypotheses: 0.15.
- Weak or conflicting evidence produces an
  insufficient-evidence classification.

## 8. Confidence Levels

| Score | Evidence confidence |
|---|---|
| Below 0.60 | Insufficient |
| 0.60 to below 0.70 | Low |
| 0.70 to below 0.85 | Moderate |
| 0.85 to 1.00 | High |

These scores are heuristic evidence-support measures,
not calibrated probabilities.

## 9. Student-Level Analytics

The engine produces:

- Error category distributions
- Classification coverage
- Confidence distributions
- Subject, chapter and topic breakdowns
- Assessment-level error patterns
- Recurring error hotspots
- Supporting question-level examples
- Associated marks lost

Classification coverage is calculated using incorrect
and skipped responses as the denominator.

Coverage must not be interpreted as classification accuracy.

## 10. Sensitivity Analysis

Three heuristic configurations are evaluated:

- Conservative
- Balanced
- Permissive

The analysis compares:

- Classification coverage
- Category distribution
- Agreement with the balanced configuration
- Category transition matrices

The balanced configuration remains the default.

Sensitivity analysis evaluates stability, not correctness.

## 11. Limitations and Next Data Needed

### Current Limitations

- No verified error-cause labels.
- Synthetic data may not reflect real student behaviour.
- Original question identifiers are unreliable.
- Question order is not confirmed navigation order.
- Actual remaining assessment time is unknown.
- Response time does not directly measure confidence.
- Student solution steps are unavailable.
- Evidence thresholds are manually selected.
- Associated marks lost do not establish causal attribution.

### Additional Data Required

- Corrected unique question identifiers.
- Faculty-reviewed error-cause annotations.
- Student solution steps and working notes.
- Actual question navigation and response timestamps.
- Assessment duration and remaining-time records.
- Self-reported student confidence.
- Distractor and misconception annotations.
- Academic prerequisite dependency mappings.
- Real-world longitudinal validation data.

## 12. Future Improvements

After obtaining verified faculty annotations:

1. Evaluate rule precision and recall.
2. Refine evidence thresholds.
3. Compare against interpretable supervised models.
4. Use student-separated evaluation splits.
5. Evaluate calibration and generalization.
6. Introduce faculty feedback and correction workflows.

## 13. Dependencies

- Python
- Pandas
- NumPy
- Matplotlib
- Pytest

No external LLM, paid API or trained classification
model is required.
