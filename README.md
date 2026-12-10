# RougeClasses Intelligence

### Explainable Student Performance Intelligence Engine

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-purple)
![Testing](https://img.shields.io/badge/Testing-Pytest-green)
![Version](https://img.shields.io/badge/Version-0.9.0-teal)

RougeClasses Intelligence is an explainable educational analytics platform that transforms question-level assessment data into actionable student and teacher insights.

Developed as a technical assessment prototype for the RougeClasses AI/ML Intern role at RougeCodes Technology & Digital Product Engineering Pvt. Ltd.

## Problem Statement

Traditional assessment systems primarily display marks, accuracy and rankings. These metrics alone do not explain why students struggle or what they should study next.

RougeClasses Intelligence addresses this problem by combining academic performance analytics, historical evidence, behavioral timing patterns and transparent recommendation rules.

## Key Features

### Student Intelligence

- Overall and assessment-level performance analytics.
- Subject, chapter, topic and difficulty breakdowns.
- Academic strengths and learning gaps.
- Historical performance trends.
- Explainable Error DNA hypotheses.
- Time-Confidence Matrix.
- Weighted readiness index.
- Top three evidence-backed learning priorities.
- Personalized learning recommendations.
- Adaptive 48-hour study plan.
- Downloadable intelligence reports.

### Teacher Intelligence

- Batch-level performance analytics.
- Same-track student comparisons.
- Chapter accuracy and miss-rate heatmaps.
- Batch Error DNA distributions.
- Timing and correctness patterns.
- Evidence-backed reteaching priorities.
- Faculty attention flags.
- Downloadable teacher reports.

### Data Quality and Explainability

- Schema and semantic validation.
- Duplicate identifier detection.
- Referential integrity verification.
- Safe data enrichment.
- Historical data leakage prevention.
- Explicit insufficient-evidence handling.
- Documented assumptions and limitations.

## Dataset

The supplied dataset is fully synthetic.

| Dataset characteristic | Count |
|---|---:|
| Students | 50 |
| JEE students | 25 |
| NEET students | 25 |
| Batches | 4 |
| Assessment sessions | 250 |
| Question metadata records | 360 |
| Question-level attempts | 22,500 |

The dataset is not real student data and does not represent an official JEE or NEET examination format.

The original supplied datasets are excluded from public version control.

## System Architecture

```text
Raw CSV Datasets
       |
       v
Data Validation and Quality Reporting
       |
       v
Normalization and Feature Engineering
       |
       v
Enriched Intelligence Dataset
       |
       v
+-----------------------------------+
| Performance and Trend Analytics   |
| Error DNA Engine                  |
| Time-Confidence Engine            |
| Readiness Engine                  |
| Learning Priority Engine          |
| Recommendation Engine             |
| Study Planning Engine             |
+-----------------------------------+
       |
       v
Student and Batch Intelligence Services
       |
       v
Streamlit Dashboards and Report Exports
```

## Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python |
| Data processing | Pandas, NumPy |
| Statistical utilities | SciPy |
| Exploratory analysis | Jupyter, Matplotlib, Seaborn |
| Application interface | Streamlit |
| Interactive visualization | Plotly |
| Data persistence | CSV and JSON |
| Testing | Pytest |
| Code quality | Ruff |
| Version control | Git |

The intelligence engine uses deterministic statistical calculations and configurable evidence-based heuristics.

No trained ML model, external LLM inference service or paid API is required at runtime.

## Installation

### Prerequisites

- Python 3.12
- Git
- Supplied assessment datasets

### 1. Obtain the repository

Clone the authorized repository or extract the submitted project archive.

Open a terminal in the RougeClasses project directory.

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure the dataset

Place the original supplied CSV files in the following directory:

```text
data/raw/
├── students.csv
├── tests.csv
├── questions.csv
└── attempts.csv
```

### 5. Validate and preprocess the data

```bash
python -m scripts.generate_quality_report
python -m scripts.prepare_data
python -m scripts.verify_preprocessing
```

The source dataset contains identifier defects. These are reported explicitly, and the supported analytical pipeline proceeds with documented limitations.

### 6. Launch the application

```bash
python -m streamlit run app.py
```

Open the local application at:

http://localhost:8501

## Application Pages

| Page | Purpose |
|---|---|
| Overview | Dataset and platform summary |
| Student Intelligence | Individual performance and personalized learning insights |
| Teacher Intelligence | Batch analytics and faculty decision support |
| Data Quality | Validation findings and source limitations |
| Methodology | Explanation of analytical approaches |

## Analytical Methodology

### Error DNA

The Error DNA engine evaluates possible error causes using historical performance, timing, question difficulty and assessment position.

Supported hypotheses include conceptual gaps, procedural slips, time pressure and careless or misread responses.

Unsupported or ambiguous cases are classified as insufficient evidence.

Trick or pattern blindness and missing prerequisites require additional evidence.

### Time-Confidence Matrix

Attempted questions are classified into four observable timing and correctness categories:

- Fast and correct.
- Slow and correct.
- Fast and incorrect.
- Slow and incorrect.

Skipped questions and unavailable timing evidence are reported separately.

### Readiness Index

The readiness index combines four configurable components:

| Component | Weight |
|---|---:|
| Score achievement | 45% |
| Accuracy | 30% |
| Attempt coverage | 15% |
| Timing efficiency | 10% |

Readiness is an internal heuristic and not an official examination rank or qualification prediction.

### Learning Priorities

Topic priorities combine miss rate, marks lost and recurring poor performance.

The engine selects up to three eligible priorities and generates recommendations with supporting evidence.

### Study Planning

The study planner distributes available learning time across selected priorities over a 48-hour period.

It includes revision, guided practice, independent practice and reassessment.

## Generate Sample Reports

```bash
python -m scripts.generate_sample_reports
```

Generated reports are stored in:

```text
sample_outputs/
├── student_reports/
│   ├── jee/
│   └── neet/
├── batch_reports/
│   ├── jee-a/
│   ├── jee-b/
│   ├── neet-a/
│   └── neet-b/
└── manifest.json
```

Reports include Markdown, JSON and CSV outputs.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

Generate testing evidence:

```bash
python -m pytest -v --junitxml=data/processed/pytest_results.xml
python -m scripts.audit_test_suite
python -m scripts.benchmark_engine
python -m scripts.generate_final_testing_report
```

The test suite covers:

- Data validation.
- Feature engineering.
- Analytical calculations.
- Edge cases.
- Historical data leakage.
- Dataset regression.
- Student and batch report integration.
- Export serialization.
- Streamlit application smoke tests.

Actual testing results and performance benchmarks are documented in docs/TESTING_REPORT.md.

## Project Structure

```text
RougeClasses/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── src/
│   ├── config.py
│   ├── data/
│   ├── features/
│   ├── intelligence/
│   ├── services/
│   └── ui/
├── scripts/
├── tests/
├── docs/
└── sample_outputs/
```

## Documentation

- [Technical Approach](docs/TECHNICAL_APPROACH.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Error DNA Methodology](docs/ERROR_DNA_METHODOLOGY.md)
- [Intelligence Methodology](docs/INTELLIGENCE_METHODOLOGY.md)
- [Assumptions and Limitations](docs/ASSUMPTIONS_AND_LIMITATIONS.md)
- [Testing Report](docs/TESTING_REPORT.md)
- [User Guide](docs/USER_GUIDE.md)
- [Requirements Traceability](docs/REQUIREMENTS_TRACEABILITY.md)

## Limitations and Next Data Needed

The supplied question and attempt identifiers are not sufficiently unique for direct question-level joins.

The implementation preserves source records and uses a composite internal attempt identity.

Error DNA categories are hypotheses rather than confirmed learning diagnoses. Timing patterns do not directly measure psychological confidence.

Additional data required for improved intelligence includes:

- Corrected unique identifiers.
- Student solution steps.
- Faculty-labelled error causes.
- Question-pattern labels.
- Prerequisite concept mappings.
- Self-reported confidence.
- Calibrated question difficulty.
- Actual examination outcomes.
- Intervention follow-up assessments.

See the detailed assumptions and limitations documentation.

## Development Assistance

Open-source Python libraries are used for data processing, visualization, application development and testing.

Generative AI assistance was used for development guidance, code drafting, debugging, test design and documentation.

The runtime intelligence engine does not rely on generative AI inference.

## Data Usage

This repository is intended for authorized technical assessment evaluation.

Supplied datasets and derived student-level outputs must not be publicly distributed without authorization.

## Project Status

Technical assessment prototype.

Version: 0.9.0.