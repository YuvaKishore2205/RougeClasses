
# RougeClasses Intelligence

An explainable Student Performance Intelligence Engine
for synthetic JEE and NEET coaching assessment data.

## Project Objective

Transform question-level assessment responses into
transparent academic insights for students and teachers.

## Planned Features

- Dataset validation and preprocessing
- Student performance analytics
- Subject, chapter and topic analysis
- Time-confidence classification
- Explainable Error DNA analysis
- Student readiness assessment
- Personalized study recommendations
- Teacher and batch intelligence
- Interactive analytical dashboards

## Technology Stack

- Python 3.12
- Pandas
- NumPy
- SciPy
- Streamlit
- Plotly
- Pytest

## Design System

- Graphite: #252B32
- Deep Teal: #23645D
- Warm White: #F7F7F2
- Sage Green: #548568
- Ochre: #BD8B36
- Muted Red: #B54C4C
- Typography: IBM Plex Sans
- Numerical Typography: IBM Plex Mono

## Installation

Create a virtual environment:

    py -3.12 -m venv .venv

Activate the environment on Windows:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

## Dataset Setup

Place the supplied CSV files inside data/raw/:

- students.csv
- tests.csv
- questions.csv
- attempts.csv

The original assessment dataset is excluded from
version control.

## Run the Application

    python -m streamlit run app.py

## Current Development Status

Phase 1: Environment setup and application smoke test.

The core analytical and diagnostic functionality
is not implemented yet.

## Data Disclaimer

This project uses synthetic assessment data.
It does not represent an official JEE or NEET
examination format.

Diagnostic classifications will be presented as
evidence-backed hypotheses rather than confirmed
student misconceptions.

## Development Assistance

AI-assisted guidance is used for learning, planning,
implementation support and debugging.

The final documentation will record the actual tools,
libraries, methods and assistance used.

## Development Status

### Phase 1 — Project Foundation

- Python virtual environment and dependency management
- Modular project structure
- Git version control
- RougeClasses academic analytics design system
- Initial Streamlit application

### Phase 2 — Data Foundation

- Centralized configuration and dataset schemas
- Reusable CSV data loading
- Structural and semantic validation
- Identifier and relationship integrity checks
- Exploratory data analysis
- SHA-256 dataset fingerprinting
- Structured JSON and Markdown validation reports
- Automated unit, regression and integration tests
- Interactive Data Quality dashboard
- Analytical eligibility safeguards

### Known Source-Data Limitations

The supplied synthetic dataset contains non-unique original question and attempt identifiers.

The pipeline preserves valid assessment records and uses a validated composite attempt key. Direct question-ID joins are prohibited.

Supported analytical operations are explicitly separated from unsupported diagnostic claims.

### Running Data Validation

```powershell
python -m scripts.generate_quality_report
```

### Running Automated Tests

```powershell
python -m pytest -v
```

### Running the Application

```powershell
python -m streamlit run app.py
```

Navigate to the Data Quality workspace to inspect validation results, regenerate reports and review analytical eligibility.

## Data Preparation

Generate the intelligence-ready assessment dataset:

    python -m scripts.generate_quality_report
    python -m scripts.prepare_data

The preprocessing pipeline performs:

- Source data validation
- Datatype normalization
- Composite attempt identity generation
- Safe contextual enrichment
- Response and scoring feature engineering
- Difficulty-adjusted timing analysis
- Assessment position analysis
- Leakage-safe historical performance analysis
- Final dataset integrity validation

The supplied dataset produces 22,500 records
with 54 columns, including 35 engineered features.

Generated files:

- data/processed/enriched_attempts.csv
- data/processed/preprocessing_report.json

Processed datasets are excluded from version control.
Raw data fingerprints and processed file checksums
are used to detect stale or modified datasets.


## Phase 3 — Data Preprocessing

Status: Completed after successful verification.

### Implemented Features

- Safe datatype normalization
- Composite attempt identifiers
- Student and assessment enrichment
- Response and scoring features
- Difficulty-adjusted timing features
- Assessment position features
- Leakage-safe historical performance features
- Processed dataset persistence
- Dataset fingerprint verification
- Feature contract validation

### Generate Processed Data

    python -m scripts.prepare_data

### Verify Preprocessing

    python -m scripts.verify_preprocessing

### Run Automated Tests

    python -m pytest -v

### Dataset Summary

- Assessment records: 22,500
- Original columns: 19
- Engineered features: 35
- Total columns: 54
- Students: 50
- Assessment sessions: 250

### Analytical Limitations

The supplied dataset contains duplicate original
question and attempt identifiers.

The preprocessing pipeline preserves the original
identifiers and generates unique internal attempt
identifiers using validated composite keys.

Historical features exclude current and future
assessment outcomes.

Timing classifications and historical evidence
thresholds are transparent heuristics, not
confirmed learning or psychological diagnoses.

## Performance Intelligence Engine

The performance engine calculates:

- Assessment scores and maximum scores
- Correct, incorrect and skipped responses
- Accuracy, attempt rate and miss rate
- Marks lost and normalized score percentages
- Response timing statistics
- Student and assessment performance
- Subject, chapter, topic and difficulty analytics
- Minimum analytical evidence indicators
- Historical assessment cutoffs

Run performance inspection:

    python -m scripts.inspect_performance

Run academic analytics inspection:

    python -m scripts.inspect_academic_analytics

Undefined accuracy is preserved when no questions
are attempted.

Academic percentages are calculated from aggregated
response counts rather than averaging percentages.

Evidence thresholds are configurable heuristics
and do not represent validated learning diagnoses.

### Assessment Trend Intelligence

- Assessment-wise performance history
- First-to-latest performance changes
- Linear regression slope
- Recent performance comparison
- Performance variability
- Subject-level trends
- Historical assessment cutoffs

Run:

    python -m scripts.inspect_trends

### Academic Strength and Weakness Intelligence

- Evidence-backed academic classification
- Configurable performance thresholds
- Strength identification
- Potential learning-gap identification
- Marks-loss-based remediation priorities
- Insufficient-evidence handling
- Transparent diagnostic explanations

Run:

    python -m scripts.inspect_strength_weakness

Trend classifications and diagnostic thresholds
are descriptive heuristics rather than validated
predictions or confirmed learning diagnoses.

An undefined accuracy value is not treated as zero.

### Time-Confidence Intelligence

- Difficulty-adjusted response timing
- Fast-correct and slow-correct classifications
- Fast-incorrect and slow-incorrect classifications
- Separate skipped and unavailable timing categories
- Timing coverage and response efficiency
- Subject, chapter, difficulty and assessment breakdowns

Run:

    python -m scripts.inspect_time_confidence

### Student Performance Service

The student service combines:

- Student profile
- Overall and latest assessment performance
- Academic performance breakdowns
- Assessment history and trends
- Academic strengths and potential learning gaps
- Time-Confidence analysis
- Evidence indicators and limitations

Run:

    python -m scripts.inspect_student_service

### Performance Engine Verification

Verify all students:

    python -m scripts.verify_performance_engine

Timing and correctness are behavioural proxies,
not direct measurements of confidence.

Performance classifications are configurable
heuristics and do not establish confirmed error causes.


## Error DNA Intelligence Engine

The Error DNA engine generates explainable,
evidence-supported error hypotheses from historical
performance, response timing, difficulty and
assessment position.

Supported hypotheses:

- Conceptual gap
- Procedural slip
- Time pressure
- Careless or misread

Weak or conflicting evidence is classified as
insufficient evidence.

Trick-pattern blindness and missing prerequisites
require additional data and are not automatically
assigned.

### Run Error DNA Analysis

```bash
python -m scripts.inspect_error_dna
python -m scripts.inspect_error_analytics
python -m scripts.inspect_student_error_report
```

### Run Sensitivity Analysis

```bash
python -m scripts.analyze_error_sensitivity
```

### Verify Error DNA

```bash
python -m scripts.verify_error_dna
```

See `docs/ERROR_DNA_METHODOLOGY.md` for analytical
rules, confidence interpretation and limitations.

Error DNA confidence scores are heuristic evidence
scores, not calibrated probabilities.

## Student Intelligence Engine

The intelligence layer provides:

- Question-level performance analytics
- Subject, chapter and topic diagnostics
- Historical assessment trends
- Difficulty-adjusted Time-Confidence Matrix
- Explainable Error DNA hypotheses
- Weighted student readiness scoring
- Top three learning priorities
- Evidence-backed recommendations
- Personalized 48-hour study plans

### Generate intelligence reports

```powershell
python -m scripts.inspect_intelligence_service