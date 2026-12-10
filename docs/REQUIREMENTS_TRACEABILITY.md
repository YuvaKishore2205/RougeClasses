# RougeClasses — Requirements Traceability Matrix

## 1. Purpose

This document maps the technical assessment requirements to implementation components and verification evidence.

Implementation coverage does not imply that an evaluator has independently accepted or validated the feature.

## 2. Data Handling and Validation

| Requirement | Implementation | Verification |
|---|---|---|
| Load supplied datasets | src/data/loader.py | Loader and integration tests |
| Validate required fields | src/data/schemas.py | Schema validation tests |
| Detect missing values | Data validation pipeline | Data Quality dashboard |
| Detect duplicate identifiers | Semantic validation | Validation report |
| Verify relationships | src/data/relationships.py | Referential integrity tests |
| Validate response and scoring consistency | Semantic validation | Regression tests |
| Preserve question-level records | Preprocessing pipeline | Record conservation tests |
| Handle unsafe question joins | Composite attempt identity | Pipeline integration tests |

## 3. Performance Analytics

| Requirement | Implementation | Verification |
|---|---|---|
| Score and maximum score | performance.py | Performance tests |
| Accuracy and attempt coverage | performance.py | Edge-case tests |
| Correct, incorrect and skipped counts | performance.py | Dataset regression |
| Subject performance | academic_analytics.py | Academic breakdown |
| Chapter performance | academic_analytics.py | Academic breakdown |
| Topic performance | academic_analytics.py | Academic breakdown |
| Five-assessment trends | trend_analysis.py | Assessment history |
| Strengths and weaknesses | strength_weakness.py | Academic Gaps dashboard |

## 4. Error DNA

| Requirement | Implementation | Verification |
|---|---|---|
| Conceptual gap hypothesis | error_rules.py | Error DNA tests |
| Procedural slip hypothesis | error_rules.py | Error DNA tests |
| Time pressure hypothesis | error_rules.py | Error DNA tests |
| Careless or misread hypothesis | error_rules.py | Error DNA tests |
| Trick or pattern blindness | Additional-data requirement | Methodology documentation |
| Missing prerequisite knowledge | Additional-data requirement | Methodology documentation |
| Supporting evidence | error_evidence.py | Evidence examples |
| Confidence and ambiguity handling | error_dna.py | Classification tests |
| Insufficient evidence | error_dna.py | Edge-case tests |
| Error distribution | error_analytics.py | Student and teacher reports |

## 5. Time-Confidence Matrix

| Requirement | Implementation | Verification |
|---|---|---|
| Difficulty-based expected times | Timing feature engineering | Regression tests |
| Fast-correct classification | time_confidence.py | Timing tests |
| Slow-correct classification | time_confidence.py | Timing tests |
| Fast-incorrect classification | time_confidence.py | Timing tests |
| Slow-incorrect classification | time_confidence.py | Timing tests |
| Separate skipped responses | time_confidence.py | Distribution conservation |
| Explain behavioral limitations | Methodology documentation | Manual review |

## 6. Student Intelligence

| Requirement | Implementation | Verification |
|---|---|---|
| Readiness index | readiness.py | Readiness tests |
| Readiness trends | readiness_trends.py | Historical isolation tests |
| Academic strengths and weaknesses | strength_weakness.py | Student dashboard |
| Error DNA distribution | error_analytics.py | Student reports |
| Time-Confidence distribution | time_confidence.py | Student reports |
| Top three learning priorities | learning_priorities.py | Priority tests |
| Personalized recommendations | recommendations.py | Recommendation tests |
| 48-hour study plan | study_planner.py | Study plan tests |
| Unified student report | intelligence_service.py | Integration tests |

## 7. Teacher Intelligence

| Requirement | Implementation | Verification |
|---|---|---|
| Same-track comparisons | Batch intelligence service | Batch integration tests |
| Batch performance | Batch analytics | Teacher dashboard |
| Chapter accuracy heatmap | Teacher visualization modules | Heatmap output |
| Chapter miss-rate heatmap | Teacher visualization modules | Heatmap output |
| Reteaching priorities | Batch intelligence engine | Teacher reports |
| Faculty attention flags | Batch intelligence engine | Teacher reports |
| Error DNA distribution | Error analytics | Teacher dashboard |
| Timing distribution | Time-Confidence engine | Teacher reports |

## 8. Application and Deliverables

| Requirement | Deliverable |
|---|---|
| Working application | app.py and Streamlit interface |
| JEE student report | sample_outputs/student_reports/jee/ |
| NEET student report | sample_outputs/student_reports/neet/ |
| Teacher report | sample_outputs/batch_reports/ |
| At least five edge-case tests | tests/test_edge_cases.py |
| Setup instructions | README.md |
| Technical methodology | docs/TECHNICAL_APPROACH.md |
| Error DNA explanation | docs/ERROR_DNA_METHODOLOGY.md |
| Limitations and next data needed | docs/ASSUMPTIONS_AND_LIMITATIONS.md |
| Testing evidence | docs/TESTING_REPORT.md |
| Product walkthrough | Final demonstration video or live walkthrough |

## 9. Responsible Implementation

| Requirement | Approach |
|---|---|
| Avoid hardcoded analytical outputs | Runtime calculations from supplied records |
| Explain analytical decisions | Configurable rules and evidence summaries |
| Distinguish facts from hypotheses | Explicit evidence statuses and limitations |
| Protect supplied data | Exclude supplied data from public version control |
| Document external dependencies | requirements.txt and technical documentation |
| Disclose development assistance | README and limitations documentation |
| Prevent historical leakage | Strict assessment cutoffs and isolation tests |

## 10. Verification Status

The automated testing report contains the actual local test results.

Generated sample reports provide evidence of analytical output.

Final release verification requires reviewing the deliverables, confirming repository access and completing the demonstration.

No numerical assessment grade or independent evaluator approval is claimed.