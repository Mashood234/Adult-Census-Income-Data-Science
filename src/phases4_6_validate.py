"""
Phases 4–6 combined validation.
Data validation, output validation, notebook + documentation check.
Read-only.
"""
import os, json
import pandas as pd
import numpy as np

ROOT      = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_PATH  = os.path.join(ROOT, "dataset",  "adult.csv")
CLN_PATH  = os.path.join(ROOT, "outputs",  "cleaned_adult.csv")
DIR_B     = os.path.join(ROOT, "outputs",  "before_cleaning")
DIR_A     = os.path.join(ROOT, "outputs",  "after_cleaning")
NB_PATH   = os.path.join(ROOT, "notebooks","data_analysis.ipynb")
README    = os.path.join(ROOT, "README.md")
REQS      = os.path.join(ROOT, "requirements.txt")

SEP = "=" * 60

# ── PHASE 4: DATA VALIDATION ─────────────────────────────────────────────────
print(SEP)
print("  PHASE 4 — DATA VALIDATION")
print(SEP)

df_raw = pd.read_csv(RAW_PATH)
df_cln = pd.read_csv(CLN_PATH)

# 4a. Original dataset shape
raw_rows_ok = df_raw.shape[0] == 48842
raw_cols_ok = df_raw.shape[1] == 15
print(f"  Original rows    : {df_raw.shape[0]:,}  (expected 48,842)  {'PASS' if raw_rows_ok else 'FAIL'}")
print(f"  Original columns : {df_raw.shape[1]}    (expected 15)      {'PASS' if raw_cols_ok else 'FAIL'}")

# 4b. Original ? count
q_raw = sum((df_raw[c].astype(str).str.strip() == "?").sum() for c in df_raw.columns)
q_ok  = q_raw == 6465
print(f"  Original '?' cnt : {q_raw:,}  (expected 6,465)  {'PASS' if q_ok else 'FAIL'}")

# 4c. Original NaN count
nan_raw = df_raw.isnull().sum().sum()
print(f"  Original NaN     : {nan_raw}  (expected 0)      {'PASS' if nan_raw == 0 else 'FAIL'}")

# 4d. Original column names still have hyphens
has_hyphens = any("-" in c for c in df_raw.columns)
print(f"  Original hyphens : {has_hyphens}  (expected True)   {'PASS' if has_hyphens else 'FAIL'}")

# 4e. Cleaned dataset shape
cln_rows_ok = df_cln.shape[0] == 48789
print(f"\n  Cleaned rows     : {df_cln.shape[0]:,}  (expected 48,789)  {'PASS' if cln_rows_ok else 'FAIL'}")
print(f"  Cleaned columns  : {df_cln.shape[1]}    (expected 15)")

# 4f. No ? remaining
q_cln = sum((df_cln[c].astype(str).str.strip() == "?").sum() for c in df_cln.columns)
print(f"  Cleaned '?' cnt  : {q_cln}  (expected 0)      {'PASS' if q_cln == 0 else 'FAIL'}")

# 4g. No NaN remaining
nan_cln = df_cln.isnull().sum().sum()
print(f"  Cleaned NaN      : {nan_cln}  (expected 0)      {'PASS' if nan_cln == 0 else 'FAIL'}")

# 4h. No duplicates
dup_cln = df_cln.duplicated().sum()
print(f"  Cleaned dups     : {dup_cln}  (expected 0)      {'PASS' if dup_cln == 0 else 'FAIL'}")

# 4i. Cleaned column names have underscores (not hyphens)
clean_has_underscore = "educational_num" in df_cln.columns
clean_no_hyphen      = not any("-" in c for c in df_cln.columns)
print(f"  Cols normalised  : underscores={clean_has_underscore}, no-hyphens={clean_no_hyphen}  {'PASS' if (clean_has_underscore and clean_no_hyphen) else 'FAIL'}")

# 4j. income column preserved as string labels
income_dtype_ok = df_cln["income"].dtype == object or str(df_cln["income"].dtype) == "str"
income_vals_ok  = set(df_cln["income"].unique()) == {"<=50K", ">50K"}
print(f"  income labels    : {df_cln['income'].unique().tolist()}  {'PASS' if income_vals_ok else 'FAIL'}")

# ── PHASE 5: EDA AND OUTPUT VALIDATION ───────────────────────────────────────
print()
print(SEP)
print("  PHASE 5 — EDA AND OUTPUT VALIDATION")
print(SEP)

expected_before = [
    "01_missing_value_heatmap.png","02_missing_values_bar.png",
    "03_income_distribution.png",  "04_age_distribution.png",
    "05_numerical_distributions.png","06_boxplots_outliers.png",
    "07_categorical_distributions.png","08_education_distribution.png",
    "09_gender_distribution.png",  "10_workclass_distribution.png",
    "11_hours_per_week.png","12_capital_gain_loss.png",
    "13_correlation_heatmap.png",
]
expected_after = [
    "scaling_comparison.png",
    "01_numerical_distributions_after.png","02_boxplots_after.png",
    "03_income_distribution_after.png","04_categorical_distributions_after.png",
    "05_correlation_heatmap_after.png","06_row_count_comparison.png",
    "07_missing_values_comparison.png",
]

min_size_bytes = 10 * 1024  # 10 KB minimum — empty/broken charts would be smaller

print(f"\n  before_cleaning ({len(expected_before)} expected):")
before_pass = True
for f in expected_before:
    fp = os.path.join(DIR_B, f)
    exists = os.path.exists(fp)
    size   = os.path.getsize(fp) if exists else 0
    ok     = exists and size >= min_size_bytes
    if not ok: before_pass = False
    print(f"    {'OK' if ok else 'FAIL':4}  {f}  ({size//1024} KB)")

print(f"\n  after_cleaning ({len(expected_after)} expected):")
after_pass = True
for f in expected_after:
    fp = os.path.join(DIR_A, f)
    exists = os.path.exists(fp)
    size   = os.path.getsize(fp) if exists else 0
    ok     = exists and size >= min_size_bytes
    if not ok: after_pass = False
    print(f"    {'OK' if ok else 'FAIL':4}  {f}  ({size//1024} KB)")

total_charts = len(expected_before) + len(expected_after)
print(f"\n  Total charts verified : {total_charts}  {'PASS' if (before_pass and after_pass) else 'FAIL'}")
print(f"  cleaned_adult.csv     : {os.path.getsize(CLN_PATH)//1024} KB  {'PASS' if os.path.exists(CLN_PATH) else 'FAIL'}")

# ── PHASE 6: NOTEBOOK AND DOCUMENTATION VALIDATION ───────────────────────────
print()
print(SEP)
print("  PHASE 6 — NOTEBOOK AND DOCUMENTATION VALIDATION")
print(SEP)

with open(NB_PATH, "r", encoding="utf-8") as f:
    nb = json.load(f)

code_cells  = [c for c in nb["cells"] if c["cell_type"] == "code"]
md_cells    = [c for c in nb["cells"] if c["cell_type"] == "markdown"]
max_ec      = max((c.get("execution_count") or 0) for c in code_cells)
exec_list   = [c.get("execution_count") for c in code_cells]
sequential  = exec_list == list(range(1, max_ec + 1))
error_n     = sum(1 for c in code_cells
                  for o in c.get("outputs", [])
                  if o.get("output_type") == "error")
output_n    = sum(1 for c in code_cells if c.get("outputs"))

print(f"\n  Code cells          : {len(code_cells)}  (expected 62)")
print(f"  Max exec count      : {max_ec}  (expected 62)")
print(f"  Sequential 1..62    : {sequential}  PASS" if sequential else f"  Sequential 1..62    : {sequential}  FAIL")
print(f"  Cells with output   : {output_n}  (expected 60)")
print(f"  Error outputs       : {error_n}  (expected 0)  {'PASS' if error_n == 0 else 'FAIL'}")

# Phase 3.5 academic note
phase35_md = ""
for c in md_cells:
    src = "".join(c.get("source", []))
    if "3.5" in src and "Handle Missing" in src:
        phase35_md = src
        break

has_note = "Academic note on imputation limitations" in phase35_md
has_pct  = "9.5%" in phase35_md
has_unk  = "Unknown" in phase35_md
print(f"\n  Phase 3.5 academic note   : {'PASS' if has_note else 'FAIL'}")
print(f"  Phase 3.5 9.5% figure     : {'PASS' if has_pct  else 'FAIL'}")
print(f"  Phase 3.5 Unknown mention : {'PASS' if has_unk  else 'FAIL'}")

# README checks
with open(README, "r", encoding="utf-8") as f:
    rm = f.read()

readme_checks = {
    "48,842 (raw rows)"           : "48,842" in rm,
    "48,789 (cleaned rows)"       : "48,789" in rm,
    "53 rows removed"             : "53 rows" in rm,
    "whitespace normalisation"    : "whitespace" in rm,
    "Dataset Information section" : "Dataset Information" in rm,
    "Tools and Libraries section" : "Tools and Libraries" in rm,
    "How to Run section"          : "How to Run" in rm,
    "Key Findings section"        : "Key Findings" in rm,
}

print(f"\n  README checks:")
for label, result in readme_checks.items():
    print(f"    {'PASS' if result else 'FAIL':4}  {label}")

# requirements.txt checks
with open(REQS, "r", encoding="utf-8") as f:
    req_text = f.read()

req_libs = ["pandas", "numpy", "matplotlib", "seaborn", "scikit-learn",
            "jupyter", "notebook", "ipykernel"]
print(f"\n  requirements.txt checks:")
for lib in req_libs:
    present = lib in req_text
    print(f"    {'PASS' if present else 'FAIL':4}  {lib}")

print()
print(SEP)
print("  ALL PHASES COMPLETE")
print(SEP)
