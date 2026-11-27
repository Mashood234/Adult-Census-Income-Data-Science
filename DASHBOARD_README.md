# Adult Census Income — Interactive Streamlit Dashboard

## Overview

A 9-page, light-themed interactive analytics dashboard built with Streamlit and Plotly,
visualising the Adult Census Income Data Science assignment outputs.

All data is loaded **read-only** from existing project CSVs. No existing file is modified.

---

## Prerequisites

- Python 3.13.17 (`.venv313` virtual environment)
- Streamlit 1.67.0 (pre-installed)
- Plotly 7.1.0 (installed during dashboard setup)

---

## Run the Dashboard

From the project root directory:

```powershell
cd C:\Users\lenovo\Desktop\Adult-Income-Data-Science
.venv313\Scripts\python.exe -m streamlit run app.py
```

Expected output:
```
You can now view your Streamlit app in your browser.
Local URL:  http://localhost:8501
Network URL: http://[your-ip]:8501
```

---

## Dashboard Pages

| Page | Content |
|---|---|
| 1. Overview | KPI cards, pipeline stages, income chart, objectives |
| 2. Dataset Explorer | Interactive dataframe, search/filter, column info, download |
| 3. Data Cleaning | Missing value analysis, '?' counts, cleaning steps, mode imputation |
| 4. Exploratory Data Analysis | Distributions, categoricals, capital analysis, correlation, scatter |
| 5. Outlier Analysis | IQR table, interactive boxplots, retention decisions |
| 6. Feature Engineering | Age_Group, Work_Hours_Category, Capital_Gain_Indicator analysis |
| 7. Transformations & Scaling | log1p before/after, StandardScaler/MinMaxScaler interactive |
| 8. Comparative Analysis | 3-stage comparison table, skewness reduction chart |
| 9. About Project | Academic context, objectives, limitations, references |

---

## Files Created

| File | Purpose |
|---|---|
| `app.py` | Main Streamlit application (9 pages) |
| `dashboard_utils.py` | Shared data-loading, chart helpers, path constants |
| `assets/style.css` | Custom light-theme CSS |
| `DASHBOARD_README.md` | This file |

---

## Data Sources (Read-Only)

| File | Usage |
|---|---|
| `dataset/adult.csv` | Original dataset (never modified) |
| `outputs/cleaned_adult.csv` | After cleaning |
| `outputs/featured_adult.csv` | After feature engineering |

---

## Important Notes

- The dashboard does **not** modify any existing project file.
- All statistics are computed from actual CSV data — nothing is hardcoded or fabricated.
- Machine learning model training is not included (outside assignment scope).
- The `capital_loss` log1p skewness reduction is modest by design — zero-inflation remains.
- The app uses `pathlib.Path(__file__).resolve().parent` for robust path resolution.
