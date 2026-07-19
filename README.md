# Course Grade Analytics Pipeline

A complete grade-computation pipeline built in Python and Pandas that replicates a real university course's exact grading policy — from raw gradebook data to final letter grades — including late penalties, dropped scores, weighted categories, and a statistical midterm redemption policy.

Built for DSC 80 (The Practice of Data Science) at UC San Diego.

## What it does

Given raw gradebook data exported from a grading platform (labs, projects, discussions, checkpoints, midterm, and final exam scores), this pipeline computes each student's final grade under a realistic, multi-rule grading policy — the same kind of logic an instructor would actually need to implement by hand.

## Features

- **Automatic assignment detection** — identifies labs, projects, discussions, checkpoints, midterm, and final exam columns directly from gradebook headers, without hardcoding assignment names.
- **Tiered late-penalty system** — applies scaled score multipliers to labs based on how late a submission was (full credit within 2 hours, scaling down to 40% credit beyond 2 weeks).
- **Drop-lowest-score grading** — automatically drops each student's lowest lab score when computing their lab average.
- **Weighted final grade calculation** — combines category averages using real course weights (labs 20%, projects 30%, checkpoints 2.5%, discussions 2.5%, midterm 15%, final 30%).
- **Midterm redemption policy** — uses **z-score normalization** to let a strong final exam performance statistically replace a weak midterm score, fairly translating performance across two exams with different score distributions.
- **Section-level analytics** — identifies which course section improved the most under the redemption policy, ranks students within each section by post-redemption score, and computes what proportion of students' letter grades changed.
- **Grade distribution visualization** — an interactive Plotly heatmap showing the distribution of final letter grades across sections.

## Tech stack

- **Python**
- **Pandas** / **NumPy** — data wrangling and statistical computation
- **Plotly** — interactive visualization

## Project structure

```
proj1/
├── project.py              # Core pipeline logic (all grading functions)
├── project.ipynb            # Notebook walkthrough with explanations and testing
├── project-validation.py    # Validation/testing script
├── data/                    # Sample gradebook data
└── .OTTER_LOG                # Autograder log (Otter Grader)
```

## How the pipeline works

1. **Parse** raw gradebook columns to identify assignment categories.
2. **Score** each category — applying late penalties to labs, dropping the lowest lab score, and handling optional bonus components for projects.
3. **Weight and combine** category scores into an overall percentage.
4. **Apply the redemption policy** — recompute the midterm contribution using z-score-normalized final exam performance where it benefits the student.
5. **Assign letter grades** based on standard cutoffs (A/B/C/D/F).
6. **Analyze and visualize** — surface section-level trends and render a heatmap of grade distribution.

## Notes

This pipeline was built and validated against a real course's autograder (Otter Grader) to ensure it exactly matches the intended grading policy, including edge cases like missing submissions and late penalty tiers.
