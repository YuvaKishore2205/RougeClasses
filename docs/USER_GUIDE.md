# RougeClasses Intelligence — User Guide

## 1. Launch the Application

Activate the project virtual environment and execute:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in a web browser.

Ensure the supplied dataset has been validated and preprocessed before launching the analytical dashboards.

## 2. Overview Page

The Overview page provides a summary of the available students, batches, assessments and question-level records.

Use the sidebar to navigate between application pages.

## 3. Student Intelligence

### Select a student

1. Open Student Intelligence.
2. Select the examination track.
3. Select the batch.
4. Select a student.
5. Select the assessment cutoff.
6. Configure the daily study-time budget.

The report uses only assessments up to the selected cutoff.

### Performance

Review the latest and cumulative scores, accuracy, attempt rate, miss rate and historical performance trends.

### Academic Gaps

Explore subject, chapter, topic and difficulty-level performance.

Review academic strengths, weaknesses and areas requiring additional evidence.

### Error DNA

Inspect possible error categories, evidence scores and supporting explanations.

Insufficient evidence indicates that the available records do not support a reliable hypothesis.

### Time-Confidence

Review fast-correct, slow-correct, fast-incorrect and slow-incorrect response patterns.

Skipped questions are reported separately.

### Readiness

Review the internal readiness index, contributing components and historical changes.

The readiness index is not an official examination rank or qualification probability.

### Action Plan

Review the highest-priority learning topics, personalized recommendations and suggested 48-hour study plan.

Adjust the daily study budget to generate a suitable schedule.

## 4. Teacher Intelligence

### Select a cohort

1. Open Teacher Intelligence.
2. Select JEE or NEET.
3. Select the desired batch or available track-level cohort.
4. Select the assessment cutoff.

### Batch Performance

Review overall cohort performance and assessment trends.

### Student Comparison

Compare student performance within the selected examination track.

These comparisons are descriptive and do not represent official examination rankings.

### Chapter Heatmaps

Use accuracy and miss-rate heatmaps to identify academic areas requiring attention.

Missing or insufficient evidence must not be interpreted as zero performance.

### Reteaching Priorities

Review chapters that meet the configured evidence and performance thresholds for reteaching.

### Faculty Attention

Review students flagged for additional faculty assessment.

Inspect the supporting reasons before deciding on an intervention.

### Error DNA and Timing

Review aggregate behavioral and error-hypothesis distributions to identify potential cohort-level learning patterns.

## 5. Data Quality

The Data Quality page displays validation findings, dataset characteristics and analytical eligibility.

The supplied source data contains identifier defects.

The application preserves source records and proceeds only through supported analytical relationships.

## 6. Methodology

The Methodology page explains the analytical calculations, configurable rules, evidence requirements and limitations.

## 7. Export Reports

Use the available dashboard download controls to export supported report formats.

To generate all sample submission reports:

```bash
python -m scripts.generate_sample_reports
```

Reports are saved in sample_outputs/.

## 8. Troubleshooting

### Missing dataset

Verify that the four supplied CSV files exist inside data/raw/.

### Missing or outdated processed dataset

Run:

```bash
python -m scripts.generate_quality_report
python -m scripts.prepare_data
```

Restart the application if necessary.

### Missing Python dependency

Activate the virtual environment and run:

```bash
python -m pip install -r requirements.txt
```

### Application startup failure

Run the automated application smoke tests:

```bash
python -m pytest tests/test_application.py -v
```

## 9. Responsible Interpretation

The application provides educational decision support.

Error DNA hypotheses, readiness scores, reteaching priorities and faculty attention flags must be interpreted alongside human judgment and available evidence.

The application must not be used as the sole basis for high-stakes educational decisions.