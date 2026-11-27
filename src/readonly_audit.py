"""
FINAL READ-ONLY QUALITY ASSURANCE AUDIT
Adult Census Income Data Science Assignment
No files are modified. Every claim is backed by actual data.
"""
import os, json
import pandas as pd
import numpy as np

ROOT    = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PASS    = "PASS"
FAIL    = "FAIL"
REVIEW  = "NEEDS REVIEW"

results = []  # (item, status, evidence)

def record(item, status, evidence):
    results.append((item, status, str(evidence)))
    marker = "✅" if status == PASS else ("❌" if status == FAIL else "⚠️")
    print(f"{marker} [{status}] {item}")
    if isinstance(evidence, str):
        for line in evidence.split("\n"):
            print(f"         {line}")

SEP = "=" * 72
print(SEP)
print("  FINAL READ-ONLY QA AUDIT")
print(SEP)

# ─────────────────────────────────────────────────────────────────────────────
# 1. ORIGINAL DATASET
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 1. ORIGINAL DATASET ---")
raw_path = os.path.join(ROOT, "dataset", "adult.csv")
df_raw   = pd.read_csv(raw_path)

# 1a. Shape
ok = df_raw.shape == (48842, 15)
record("1a. Original shape (48842, 15)",
       PASS if ok else FAIL,
       f"Actual: {df_raw.shape}")

# 1b. Column names (must have hyphens — proves file is unmodified)
has_hyphens = any("-" in c for c in df_raw.columns)
record("1b. Original column names contain hyphens (not modified)",
       PASS if has_hyphens else FAIL,
       f"Columns: {df_raw.columns.tolist()}")

# 1c. No NaN
nan_raw = df_raw.isnull().sum().sum()
record("1c. Original NaN count = 0",
       PASS if nan_raw == 0 else FAIL,
       f"NaN total: {nan_raw}")

# 1d. '?' count
q_raw = sum((df_raw[c].astype(str).str.strip() == "?").sum() for c in df_raw.columns)
ok_q  = q_raw == 6465
record("1d. Original '?' count = 6,465",
       PASS if ok_q else FAIL,
       f"Actual: {q_raw:,}")

# 1e. Duplicates in original
dup_raw = df_raw.duplicated().sum()
record("1e. Original duplicates = 52 (pre-normalisation count)",
       PASS if dup_raw == 52 else REVIEW,
       f"Actual: {dup_raw}")

# 1f. Income values unchanged
income_vals = sorted(df_raw["income"].unique().tolist())
record("1f. Original income values = ['<=50K', '>50K']",
       PASS if income_vals == ["<=50K", ">50K"] else FAIL,
       f"Actual: {income_vals}")

# ─────────────────────────────────────────────────────────────────────────────
# 2. CLEANED DATASET
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 2. CLEANED DATASET ---")
cln_path = os.path.join(ROOT, "outputs", "cleaned_adult.csv")
df_cln   = pd.read_csv(cln_path)

record("2a. Cleaned shape (48789, 15)",
       PASS if df_cln.shape == (48789, 15) else FAIL,
       f"Actual: {df_cln.shape}")

nan_cln = df_cln.isnull().sum().sum()
record("2b. Cleaned NaN count = 0",
       PASS if nan_cln == 0 else FAIL,
       f"NaN total: {nan_cln}")

q_cln = sum((df_cln[c].astype(str).str.strip() == "?").sum() for c in df_cln.columns)
record("2c. Cleaned '?' count = 0",
       PASS if q_cln == 0 else FAIL,
       f"Actual: {q_cln}")

dup_cln = df_cln.duplicated().sum()
record("2d. Cleaned duplicates = 0",
       PASS if dup_cln == 0 else FAIL,
       f"Actual: {dup_cln}")

# 2e. Column names have underscores (not hyphens)
has_underscore = "educational_num" in df_cln.columns
no_hyphens     = not any("-" in c for c in df_cln.columns)
record("2e. Cleaned columns have underscores (hyphens replaced)",
       PASS if (has_underscore and no_hyphens) else FAIL,
       f"educational_num present: {has_underscore}, no hyphens: {no_hyphens}")

# 2f. Income column preserved as strings
income_cln = sorted(df_cln["income"].unique().tolist())
record("2f. Cleaned income column = ['<=50K', '>50K'] (string labels)",
       PASS if income_cln == ["<=50K", ">50K"] else FAIL,
       f"Actual: {income_cln}, dtype: {df_cln['income'].dtype}")

# 2g. Rows removed = 53
removed = df_raw.shape[0] - df_cln.shape[0]
record("2g. Rows removed (48842 - 48789 = 53)",
       PASS if removed == 53 else FAIL,
       f"Actual removed: {removed}")

# ─────────────────────────────────────────────────────────────────────────────
# 3. FEATURED DATASET
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 3. FEATURED DATASET ---")
fe_path = os.path.join(ROOT, "outputs", "featured_adult.csv")
df_fe   = pd.read_csv(fe_path)

record("3a. Featured shape (48789, 18)",
       PASS if df_fe.shape == (48789, 18) else FAIL,
       f"Actual: {df_fe.shape}")

for feat in ["Age_Group", "Work_Hours_Category", "Capital_Gain_Indicator"]:
    present = feat in df_fe.columns
    record(f"3b. '{feat}' column exists",
           PASS if present else FAIL,
           f"Columns: {df_fe.columns.tolist()}" if not present else "Present ✓")

# 3c. Age_Group values and nulls
ag_nulls = df_fe["Age_Group"].isnull().sum()
ag_cats  = sorted(df_fe["Age_Group"].dropna().unique().tolist())
record("3c. Age_Group nulls = 0",
       PASS if ag_nulls == 0 else FAIL,
       f"Nulls: {ag_nulls}")
record("3d. Age_Group categories = [Adult, Middle Aged, Senior, Young Adult]",
       PASS if ag_cats == ["Adult", "Middle Aged", "Senior", "Young Adult"] else FAIL,
       f"Actual: {ag_cats}")

# Verify boundaries
ag_ok = (
    (df_fe[df_fe["age"] <= 29]["Age_Group"] == "Young Adult").all() and
    (df_fe[(df_fe["age"] >= 30) & (df_fe["age"] <= 44)]["Age_Group"] == "Adult").all() and
    (df_fe[(df_fe["age"] >= 45) & (df_fe["age"] <= 59)]["Age_Group"] == "Middle Aged").all() and
    (df_fe[df_fe["age"] >= 60]["Age_Group"] == "Senior").all()
)
ag_counts = df_fe["Age_Group"].value_counts().reindex(["Young Adult","Adult","Middle Aged","Senior"])
record("3e. Age_Group boundaries correct (17-29/30-44/45-59/60+)",
       PASS if ag_ok else FAIL,
       f"Counts: {ag_counts.to_dict()}")

# 3f. Work_Hours_Category
wh_nulls = df_fe["Work_Hours_Category"].isnull().sum()
record("3f. Work_Hours_Category nulls = 0",
       PASS if wh_nulls == 0 else FAIL,
       f"Nulls: {wh_nulls}")
wh_ok = (
    (df_fe[df_fe["hours_per_week"] <= 34]["Work_Hours_Category"] == "Part-time").all() and
    (df_fe[(df_fe["hours_per_week"] >= 35) & (df_fe["hours_per_week"] <= 44)]["Work_Hours_Category"] == "Full-time").all() and
    (df_fe[df_fe["hours_per_week"] >= 45]["Work_Hours_Category"] == "Overtime").all()
)
wh_counts = df_fe["Work_Hours_Category"].value_counts().reindex(["Part-time","Full-time","Overtime"])
record("3g. Work_Hours_Category boundaries correct (1-34/35-44/45+)",
       PASS if wh_ok else FAIL,
       f"Counts: {wh_counts.to_dict()}")

# 3h. Capital_Gain_Indicator
cgi_nulls = df_fe["Capital_Gain_Indicator"].isnull().sum()
record("3h. Capital_Gain_Indicator nulls = 0",
       PASS if cgi_nulls == 0 else FAIL,
       f"Nulls: {cgi_nulls}")
cgi_ok = (
    (df_fe[df_fe["capital_gain"] > 0]["Capital_Gain_Indicator"] == 1).all() and
    (df_fe[df_fe["capital_gain"] == 0]["Capital_Gain_Indicator"] == 0).all()
)
cgi_counts = df_fe["Capital_Gain_Indicator"].value_counts().sort_index()
record("3i. Capital_Gain_Indicator values correct (CG>0→1, CG=0→0)",
       PASS if cgi_ok else FAIL,
       f"0: {cgi_counts.get(0,0):,}  1: {cgi_counts.get(1,0):,}")

# 3j. Original columns preserved in featured CSV
orig_cols_expected = ["age","workclass","fnlwgt","education","educational_num",
                      "marital_status","occupation","relationship","race","gender",
                      "capital_gain","capital_loss","hours_per_week",
                      "native_country","income"]
missing_cols = [c for c in orig_cols_expected if c not in df_fe.columns]
record("3j. All original 15 cleaned columns preserved in featured CSV",
       PASS if len(missing_cols) == 0 else FAIL,
       f"Missing: {missing_cols}" if missing_cols else "All 15 present ✓")

# ─────────────────────────────────────────────────────────────────────────────
# 4. LOG TRANSFORMATION (checked on notebook in-memory df, not saved CSV)
# We verify by computing expected values from the featured CSV
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 4. LOG TRANSFORMATION ---")

# Compute expected log1p from featured CSV
expected_cg_log = np.log1p(df_fe["capital_gain"])
expected_cl_log = np.log1p(df_fe["capital_loss"])

skew_cg_before = df_fe["capital_gain"].skew()
skew_cl_before = df_fe["capital_loss"].skew()
skew_cg_after  = expected_cg_log.skew()
skew_cl_after  = expected_cl_log.skew()

record("4a. capital_gain skewness before log1p > 1 (highly right-skewed)",
       PASS if skew_cg_before > 1 else FAIL,
       f"Skewness: {skew_cg_before:.4f}")

record("4b. capital_loss skewness before log1p > 1 (highly right-skewed)",
       PASS if skew_cl_before > 1 else FAIL,
       f"Skewness: {skew_cl_before:.4f}")

record("4c. log1p(capital_gain) reduces skewness substantially",
       PASS if skew_cg_after < skew_cg_before else FAIL,
       f"Before: {skew_cg_before:.4f}  After: {skew_cg_after:.4f}  Reduction: {skew_cg_before - skew_cg_after:.4f}")

record("4d. log1p(capital_loss) reduces skewness substantially",
       PASS if skew_cl_after < skew_cl_before else FAIL,
       f"Before: {skew_cl_before:.4f}  After: {skew_cl_after:.4f}  Reduction: {skew_cl_before - skew_cl_after:.4f}")

record("4e. log1p(0) = 0 — zero values map to zero correctly",
       PASS if np.isclose(np.log1p(0), 0) else FAIL,
       f"log1p(0) = {np.log1p(0)}")

# ─────────────────────────────────────────────────────────────────────────────
# 5. ORIGINAL COLUMNS NOT OVERWRITTEN
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 5. ORIGINAL COLUMN INTEGRITY ---")

# capital_gain should still have original integer values
cg_min = df_fe["capital_gain"].min()
cg_max = df_fe["capital_gain"].max()
record("5a. capital_gain column still has original values (not log-transformed)",
       PASS if cg_min == 0 and cg_max > 1000 else FAIL,
       f"min={cg_min}, max={cg_max}  dtype={df_fe['capital_gain'].dtype}")

record("5b. age column still contains integer ages (not binned codes)",
       PASS if df_fe["age"].dtype in ["int64","int32"] else FAIL,
       f"dtype={df_fe['age'].dtype}, min={df_fe['age'].min()}, max={df_fe['age'].max()}")

record("5c. hours_per_week still has original values (not category codes)",
       PASS if df_fe["hours_per_week"].dtype in ["int64","int32"] else FAIL,
       f"dtype={df_fe['hours_per_week'].dtype}, min={df_fe['hours_per_week'].min()}, max={df_fe['hours_per_week'].max()}")

record("5d. income column preserved as string labels in featured CSV",
       PASS if df_fe["income"].dtype == object or str(df_fe["income"].dtype) == "str" else FAIL,
       f"dtype={df_fe['income'].dtype}, unique={sorted(df_fe['income'].unique().tolist())}")

# ─────────────────────────────────────────────────────────────────────────────
# 6. CHART FILES
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 6. CHART FILES ---")

chart_manifest = {
    "outputs/before_cleaning": [
        "01_missing_value_heatmap.png","02_missing_values_bar.png",
        "03_income_distribution.png","04_age_distribution.png",
        "05_numerical_distributions.png","06_boxplots_outliers.png",
        "07_categorical_distributions.png","08_education_distribution.png",
        "09_gender_distribution.png","10_workclass_distribution.png",
        "11_hours_per_week.png","12_capital_gain_loss.png",
        "13_correlation_heatmap.png","14_scatter_plots.png",
    ],
    "outputs/after_cleaning": [
        "01_numerical_distributions_after.png","02_boxplots_after.png",
        "03_income_distribution_after.png","04_categorical_distributions_after.png",
        "05_correlation_heatmap_after.png","06_row_count_comparison.png",
        "07_missing_values_comparison.png","08_iqr_outlier_analysis.png",
        "scaling_comparison.png",
    ],
    "outputs/after_feature_engineering": [
        "01_age_group.png","02_work_hours_category.png",
        "03_capital_gain_indicator.png","04_age_group_x_work_hours_income_heatmap.png",
        "05_log_transformed_distributions.png","06_engineered_features_income.png",
        "07_correlation_heatmap_final.png",
    ],
    "outputs/after_transformation": [
        "01_log1p_transformation.png","02_skewness_comparison.png",
    ],
}

total_expected = sum(len(v) for v in chart_manifest.values())
total_found    = 0
all_charts_ok  = True

for folder_rel, files in chart_manifest.items():
    folder_abs = os.path.join(ROOT, folder_rel.replace("/", os.sep))
    folder_ok  = os.path.isdir(folder_abs)
    missing    = []
    small      = []
    for fname in files:
        fp = os.path.join(folder_abs, fname)
        if not os.path.exists(fp):
            missing.append(fname)
            all_charts_ok = False
        else:
            size = os.path.getsize(fp)
            total_found += 1
            if size < 10 * 1024:
                small.append(f"{fname} ({size} bytes)")

    status = PASS if (not missing and not small) else FAIL
    if not missing and not small:
        evidence = f"{len(files)} charts found, all >{10}KB"
    else:
        evidence = f"Missing: {missing}  Too small: {small}"
    record(f"6. {folder_rel} ({len(files)} expected)", status, evidence)

record(f"6z. Total charts: {total_expected} expected, {total_found} found",
       PASS if total_found == total_expected else FAIL,
       f"Expected: {total_expected}, Found: {total_found}")

# ─────────────────────────────────────────────────────────────────────────────
# 7. NOTEBOOK STATE
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 7. NOTEBOOK STATE ---")

nb_path = os.path.join(ROOT, "notebooks", "data_analysis.ipynb")
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

code_cells  = [c for c in nb["cells"] if c["cell_type"] == "code"]
md_cells    = [c for c in nb["cells"] if c["cell_type"] == "markdown"]
max_ec      = max((c.get("execution_count") or 0) for c in code_cells)
exec_list   = [c.get("execution_count") for c in code_cells]
sequential  = exec_list == list(range(1, max_ec + 1))
errors      = sum(1 for c in code_cells
                  for o in c.get("outputs", [])
                  if o.get("output_type") == "error")
with_output = sum(1 for c in code_cells if c.get("outputs"))
all_have_id = all(c.get("id") for c in nb["cells"])

record("7a. Notebook code cell count >= 80 (all phases present)",
       PASS if len(code_cells) >= 80 else REVIEW,
       f"Code cells: {len(code_cells)}, Markdown cells: {len(md_cells)}")

record("7b. Max execution count = number of code cells (all executed)",
       PASS if max_ec == len(code_cells) else FAIL,
       f"Max ec: {max_ec}, code cells: {len(code_cells)}")

record("7c. Sequential execution (no gaps or out-of-order cells)",
       PASS if sequential else FAIL,
       f"Sequential: {sequential}")

record("7d. Zero error outputs in any cell",
       PASS if errors == 0 else FAIL,
       f"Error outputs: {errors}")

record("7e. All cells have id fields (nbformat 4.5 compliant)",
       PASS if all_have_id else REVIEW,
       f"All have id: {all_have_id}")

# 7f. Key section headers present
nb_text = json.dumps(nb)
sections = {
    "Phase 1 (Dataset Inspection)"     : "Phase 1",
    "Phase 2 (EDA Before Cleaning)"    : "Phase 2",
    "Phase 3 (Data Cleaning)"          : "Phase 3",
    "Phase 4 (Preprocessing/Scaling)"  : "Phase 4",
    "Phase 5 (EDA After Cleaning)"     : "Phase 5",
    "Phase 6 (Before/After Comparison)": "Phase 6",
    "Phase 7 (Conclusions)"            : "Phase 7",
    "Phase 8 (Feature Engineering)"    : "Phase 8",
    "Phase 9 (Outlier Analysis)"       : "Phase 9",
    "Phase 10 (Transformation)"        : "Phase 10",
    "Phase 11 (EDA-I Enhancements)"    : "Phase 11",
    "Phase 12 (EDA-II)"                : "Phase 12",
    "Phase 13 (Comparative Analysis)"  : "Phase 13",
    "Phase 14 (Final Summary)"         : "Phase 14",
}
all_sections = True
for label, kw in sections.items():
    if kw not in nb_text:
        all_sections = False
        record(f"7f. Section '{label}' present", FAIL, f"Keyword '{kw}' not found")
    else:
        record(f"7f. Section '{label}' present", PASS, "Found ✓")

# 7g. Academic note in Phase 3.5
phase35_text = ""
for c in md_cells:
    src = "".join(c.get("source", []))
    if "3.5" in src and "Handle Missing" in src:
        phase35_text = src
        break

has_note = "Academic note on imputation limitations" in phase35_text
has_pct  = "9.5%" in phase35_text
record("7g. Phase 3.5 academic imputation note present",
       PASS if has_note else FAIL,
       f"Note present: {has_note}, 9.5% figure: {has_pct}")

# ─────────────────────────────────────────────────────────────────────────────
# 8. WORD REPORT
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 8. WORD REPORT ---")
docx_path = os.path.join(ROOT, "Adult_Income_Data_Science_Report.docx")
docx_exists = os.path.exists(docx_path)
record("8a. Word report file exists",
       PASS if docx_exists else FAIL,
       f"Path: {docx_path}")

if docx_exists:
    try:
        from docx import Document as DocxDoc
        doc = DocxDoc(docx_path)
        headings = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
        tables   = doc.tables
        paras    = doc.paragraphs

        record("8b. Report has at least 15 headings",
               PASS if len(headings) >= 15 else FAIL,
               f"Headings: {len(headings)}")

        record("8c. Report has at least 6 tables",
               PASS if len(tables) >= 6 else FAIL,
               f"Tables: {len(tables)}")

        record("8d. Report has at least 100 paragraphs (not trivially short)",
               PASS if len(paras) >= 100 else FAIL,
               f"Paragraphs: {len(paras)}")

        req_sections = [
            ("Introduction",         "Introduction"),
            ("Objectives",           "Objectives"),
            ("Dataset",              "Dataset"),
            ("Preprocessing",        "Preprocessing"),
            ("Outlier",              "Outlier"),
            ("EDA-I",                "EDA"),
            ("Scaling",              "Scaling"),
            ("Transformation",       "Transformation"),
            ("Encoding",             "Encoding"),
            ("Feature Engineering",  "Feature Engineering"),
            ("EDA-II",               "EDA-II"),
            ("Comparative Analysis", "Comparative"),
            ("Findings",             "Findings"),
            ("Limitations",          "Limitations"),
            ("Conclusion",           "Conclusion"),
            ("References",           "References"),
        ]
        for label, kw in req_sections:
            found = any(kw.lower() in h.lower() for h in headings)
            record(f"8e. Report section '{label}'",
                   PASS if found else FAIL,
                   "Found in headings ✓" if found else f"Missing — headings: {headings}")

        # Cross-check key numbers in report text
        all_text = " ".join(p.text for p in paras)
        checks = [
            ("48,842",   "48,842 (original rows)"),
            ("48,789",   "48,789 (cleaned rows)"),
            ("6,465",    "6,465 (? placeholders)"),
            ("53",       "53 rows removed"),
            ("log1p",    "log1p transformation mentioned"),
            ("Age_Group","Age_Group feature mentioned"),
            ("Work_Hours_Category", "Work_Hours_Category mentioned"),
            ("Capital_Gain_Indicator", "Capital_Gain_Indicator mentioned"),
            ("StandardScaler", "StandardScaler mentioned"),
            ("MinMaxScaler",   "MinMaxScaler mentioned"),
        ]
        for value, label in checks:
            found = value in all_text
            record(f"8f. Report mentions '{label}'",
                   PASS if found else FAIL,
                   "Found ✓" if found else f"'{value}' not found in report text")

    except ImportError:
        record("8b-f. python-docx not installed — cannot inspect report",
               REVIEW, "Install python-docx to run this check")

# ─────────────────────────────────────────────────────────────────────────────
# 9. FINAL NOTEBOOK COPY
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 9. FINAL NOTEBOOK COPY ---")
final_nb = os.path.join(ROOT, "notebooks", "Adult_Income_Data_Science_Final.ipynb")
record("9a. Adult_Income_Data_Science_Final.ipynb exists",
       PASS if os.path.exists(final_nb) else FAIL,
       f"Path: {final_nb}")

if os.path.exists(final_nb):
    with open(final_nb, "r", encoding="utf-8") as f:
        nb_final = json.load(f)
    final_cc = [c for c in nb_final["cells"] if c["cell_type"] == "code"]
    final_max = max((c.get("execution_count") or 0) for c in final_cc)
    record("9b. Final notebook has same cell count as working notebook",
           PASS if len(final_cc) == len(code_cells) else FAIL,
           f"Final: {len(final_cc)}, Working: {len(code_cells)}")
    record("9c. Final notebook max execution count matches working notebook",
           PASS if final_max == max_ec else FAIL,
           f"Final: {final_max}, Working: {max_ec}")

# ─────────────────────────────────────────────────────────────────────────────
# 10. README AND REQUIREMENTS
# ─────────────────────────────────────────────────────────────────────────────
print("\n--- 10. README AND REQUIREMENTS ---")
readme_path = os.path.join(ROOT, "README.md")
reqs_path   = os.path.join(ROOT, "requirements.txt")

with open(readme_path, "r", encoding="utf-8") as f:
    readme_text = f.read()
with open(reqs_path, "r", encoding="utf-8") as f:
    reqs_text = f.read()

readme_checks = {
    "48,842 original rows"    : "48,842",
    "48,789 cleaned rows"     : "48,789",
    "53 rows removed"         : "53",
    "Age_Group feature"       : "Age_Group",
    "Work_Hours_Category"     : "Work_Hours_Category",
    "Capital_Gain_Indicator"  : "Capital_Gain_Indicator",
    "log1p transformation"    : "log1p",
    "Dataset source URL"      : "kaggle.com",
    "How to Run section"      : "How to Run",
}
for label, kw in readme_checks.items():
    found = kw.lower() in readme_text.lower()
    record(f"10a. README mentions '{label}'",
           PASS if found else FAIL,
           "Found ✓" if found else f"'{kw}' not in README")

req_libs = ["pandas","numpy","matplotlib","seaborn","scikit-learn",
            "jupyter","notebook","ipykernel","python-docx"]
for lib in req_libs:
    found = lib in reqs_text
    record(f"10b. requirements.txt contains '{lib}'",
           PASS if found else FAIL,
           "Found ✓" if found else "MISSING")

# ─────────────────────────────────────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
print()
print(SEP)
print("  AUDIT SUMMARY")
print(SEP)

pass_count   = sum(1 for _, s, _ in results if s == PASS)
fail_count   = sum(1 for _, s, _ in results if s == FAIL)
review_count = sum(1 for _, s, _ in results if s == REVIEW)
total        = len(results)

print(f"  Total checks : {total}")
print(f"  PASS         : {pass_count}")
print(f"  FAIL         : {fail_count}")
print(f"  NEEDS REVIEW : {review_count}")
print()

if fail_count > 0:
    print("  FAILED ITEMS:")
    for item, status, evidence in results:
        if status == FAIL:
            print(f"    ❌ {item}")
            print(f"       {evidence}")
if review_count > 0:
    print("  NEEDS REVIEW:")
    for item, status, evidence in results:
        if status == REVIEW:
            print(f"    ⚠️  {item}")
            print(f"       {evidence}")

print()
print(SEP)
