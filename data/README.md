
# RougeClasses Dataset

## Overview

This project uses the synthetic assessment dataset supplied
for the RougeClasses AI/ML Intern Technical Assessment.

The dataset does not contain real student data and does not
represent an official JEE or NEET examination format.

## Directory Structure

- raw/: Original, unmodified assessment CSV files.
- processed/: Validated and enriched datasets generated
  by the intelligence engine.

## Dataset Inventory

| File | Rows | Columns |
|---|---:|---:|
| students.csv | 50 | 6 |
| tests.csv | 250 | 8 |
| questions.csv | 360 | 12 |
| attempts.csv | 22500 | 19 |

## Data Handling Policy

1. Preserve the original dataset without modification.
2. Perform transformations programmatically.
3. Store generated datasets separately.
4. Document all data quality issues and assumptions.
5. Do not upload supplied datasets to public repositories.
6. Do not fabricate missing question identifiers.

## Known Data Quality Issues

- Question identifiers are not unique.
- Attempt identifiers are not unique.
- The combination of test_id and question_order is a
  candidate unique attempt identifier.
- Skipped questions have missing selected_option values.

Detailed validation results will be generated during
the data validation phase.

## Dataset Setup

Place the four original CSV files inside data/raw/
before running the application.
