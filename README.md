# Adult Census Income — Data Science Assignment

## Project Overview

This project delivers a complete, reproducible data science workflow on the **Adult Census Income** dataset (Kaggle, 1994 US Census). The analysis covers data inspection, cleaning, exploratory data analysis (EDA-I and EDA-II), feature scaling, mathematical transformation, categorical encoding, feature engineering, comparative analysis, and a formal Word report.

**Assignment:** Data Preprocessing, Exploratory Data Analysis and Feature Engineering  
**Course:** Data Science  
**Submission:** 26 November 2026

---

## Dataset Information

| Item | Detail |
|---|---|
| **Source** | Kaggle — Adult Census Income |
| **URL** | https://www.kaggle.com/datasets/wenruliu/adult-income-dataset |
| **File** | `dataset/adult.csv` |
| **Original Rows** | 48,842 |
| **Cleaned Rows** | 48,789 (53 rows removed during duplicate handling after whitespace normalisation) |
| **Featured Rows** | 48,789 × 18 columns (original 15 + 3 engineered features) |
| **Columns** | 15 |
| **Target Variable** | `income` (`<=50K` or `>50K`) |

---

## Tools and Libraries

| Library | Version | Purpose |
|---|---|---|
| Python | 3.13.17 | Programming language |
| Pandas | 3.1.1 | Data loading and manipulation |
| NumPy | 2.5.5 | Numerical computing and transformations |
| Matplotlib | 3.11.2 | Base visualisation |
| Seaborn | 0.13.2 | Statistical visualisation |
| Scikit-learn | 1.9.1 | StandardScaler and MinMaxScaler |
| Jupyter Notebook | 7.6.5 | Interactive analysis environment |
| python-docx | — | Word report generation |

---

## Project Workflow

### Phase 1 — Dataset Inspection
Load dataset, verify shape, display types, identify missing values and duplicates.

### Phase 2 — EDA-I (Before Cleaning)
13 charts covering income, age, numerical distributions, categorical distributions, boxplots, capital analysis, and correlation heatmap. Plus scatter plots and skewness table.

### Phase 3 — Data Cleaning
- Column names standardised (hyphens → underscores).
- `'?'` placeholders replaced with NaN, then mode-imputed.
- Whitespace stripped from all string columns.
- 53 duplicate records removed.
- Cleaned dataset: `outputs/cleaned_adult.csv` (48,789 × 15).

### Phase 4 — Data Preprocessing (Scaling & Encoding)
- StandardScaler and MinMaxScaler applied to 6 numerical columns.
- Binary mapping: `income` (0/1) and `gender` (0/1).
- One-Hot Encoding: 7 categorical columns.

### Phase 5 — EDA-II (After Cleaning)
8 updated charts including updated correlation heatmap with `income_encoded`.

### Phase 6 — Before/After Comparison
Row count comparison, missing values comparison, numerical statistics comparison, scaling summary.

### Phase 7 — Conclusions (Original)
Key EDA findings, data quality assessment, limitations.

### Phase 8 — Feature Engineering
Three new features:
- `Age_Group`: Young Adult (17–29), Adult (30–44), Middle Aged (45–59), Senior (60+)
- `Work_Hours_Category`: Part-time (1–34), Full-time (35–44), Overtime (45+)
- `Capital_Gain_Indicator`: 1 if capital_gain > 0, else 0

Feature-engineered dataset: `outputs/featured_adult.csv` (48,789 × 18).

### Phase 9 — Quantitative Outlier Analysis
IQR-based outlier detection for all 6 numerical columns. All potential outliers retained with justification.

### Phase 10 — Mathematical Transformation
`log1p` applied to `capital_gain` and `capital_loss` (zero-inflated, heavily right-skewed). Before/after skewness documented.

### Phase 11 — EDA-I Enhancements
Scatter plots (age vs hours-per-week, educational_num vs age, coloured by income). Quantitative skewness table.

### Phase 12 — EDA-II (Full)
Engineered feature income relationships, log-transformed distributions, updated correlation heatmap including transformed features.

### Phase 13 — Three-Stage Comparative Analysis
Stage A (original) → Stage B (cleaned) → Stage C (fully processed). Comparison tables and skewness reduction chart.

### Phase 14 — Final Summary
Complete project summary with chart counts, feature verification, scaling verification.

---

## Data Cleaning Techniques

| Issue | Technique | Justification |
|---|---|---|
| `'?'` placeholders | Mode imputation | Dropping ~6% would remove ~2,800 records and risk bias |
| Duplicate records | `drop_duplicates()` | Exact duplicates add no information |
| Column naming | Hyphens → underscores | Consistent Python attribute access |
| Whitespace | `.str.strip()` on all string columns | Prevents silent category mismatches |

**Note:** Missing rows in `workclass` and `occupation` have a >50K rate of ~9.5% (vs 23.9% for the full dataset), suggesting they may not be missing at random. This limitation is documented in the notebook.

---

## Feature Scaling

| Method | Formula | Result |
|---|---|---|
| StandardScaler | `z = (x − μ) / σ` | Mean ≈ 0, std ≈ 1 |
| MinMaxScaler | `(x − min) / (max − min)` | All values in [0, 1] |

Applied to: `age`, `fnlwgt`, `educational_num`, `capital_gain`, `capital_loss`, `hours_per_week`.  
Not applied to: target variable, encoded categorical columns.

---

## Mathematical Transformation

`np.log1p()` applied to `capital_gain` and `capital_loss`.  
`log1p(x) = log(1 + x)` — handles zero values without undefined results.  
Substantially reduced skewness of non-zero sub-populations.

---

## Feature Engineering

| Feature | Source | Logic | Null Count |
|---|---|---|---|
| `Age_Group` | `age` | `pd.cut(age, [0,29,44,59,100])` | 0 |
| `Work_Hours_Category` | `hours_per_week` | `pd.cut(hpw, [0,34,44,99])` | 0 |
| `Capital_Gain_Indicator` | `capital_gain` | `(capital_gain > 0).astype(int)` | 0 |

---

## Output Files

| Folder | Contents | Count |
|---|---|---|
| `outputs/before_cleaning/` | EDA-I charts (original dataset) + scatter plots | 14 |
| `outputs/after_cleaning/` | EDA-II charts + IQR outlier analysis | 9 |
| `outputs/after_feature_engineering/` | Feature engineering + EDA-II feature charts | 7 |
| `outputs/after_transformation/` | Log transformation before/after + skewness comparison | 2 |
| `outputs/cleaned_adult.csv` | Cleaned dataset (48,789 × 15) | — |
| `outputs/featured_adult.csv` | Feature-engineered dataset (48,789 × 18) | — |

**Total charts generated: 32**

---

## Project Structure

```
Adult-Income-Data-Science/
│
├── dataset/
│   └── adult.csv                              ← Original (never modified)
│
├── notebooks/
│   ├── data_analysis.ipynb                    ← Main working notebook
│   ├── data_analysis_executed.ipynb           ← Backup
│   └── Adult_Income_Data_Science_Final.ipynb  ← Final submission notebook
│
├── outputs/
│   ├── before_cleaning/      (14 charts)
│   ├── after_cleaning/       (9 charts)
│   ├── after_feature_engineering/ (7 charts)
│   ├── after_transformation/ (2 charts)
│   ├── cleaned_adult.csv
│   └── featured_adult.csv
│
├── src/                      ← Verification and report-generation scripts
│
├── Adult_Income_Data_Science_Report.docx      ← Word report (18 sections)
├── requirements.txt
└── README.md
```

---

## How to Run

### Prerequisites
```powershell
cd C:\Users\lenovo\Desktop\Adult-Income-Data-Science
.venv313\Scripts\python.exe -m pip install -r requirements.txt
```

### Run the notebook
```powershell
.venv313\Scripts\jupyter-notebook.exe notebooks\Adult_Income_Data_Science_Final.ipynb
```
Select **Kernel → Restart & Run All**.

### Execute headlessly (nbconvert)
```powershell
.venv313\Scripts\jupyter-nbconvert.exe --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 --ExecutePreprocessor.kernel_name=python3 notebooks\Adult_Income_Data_Science_Final.ipynb
```

### Verify outputs
```powershell
.venv313\Scripts\python.exe src\finalise.py
```

---

## Final Submission Deliverables

1. `notebooks/Adult_Income_Data_Science_Final.ipynb` — complete executable notebook
2. `Adult_Income_Data_Science_Report.docx` — 18-section academic Word report (1.2 MB)

---

## Important Notes

- `dataset/adult.csv` is **never modified** at any point.
- All statistics and charts are derived from actual data — nothing is fabricated.
- The notebook uses `os.path.join` with a dynamic `PROJECT_ROOT` — it works from any machine when run from the `notebooks/` directory.
- Python-docx is auto-installed by `src/build_report.py` if not present.
