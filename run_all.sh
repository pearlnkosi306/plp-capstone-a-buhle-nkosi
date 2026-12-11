#!/usr/bin/env bash
# Re-create every number, table, chart and report from scratch.  Usage:  bash run_all.sh
set -euo pipefail
cd "$(dirname "$0")"
python src/generate_data.py                                   # 1. raw data (seed 42)
jupyter nbconvert --to notebook --execute --inplace notebooks/01_cleaning.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_eda.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_analysis.ipynb
python src/build_reports.py                                   # 5. summary, slides, dashboard, report
python -m pytest -q tests                                     # 6. unit tests
echo "Done. Open reports/dashboard.html and reports/executive_summary.pdf"
