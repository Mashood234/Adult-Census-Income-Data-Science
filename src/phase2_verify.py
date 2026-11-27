"""Phase 2 Feature Engineering Verification."""
import os, json
import pandas as pd
import numpy as np

ROOT     = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_PATH = os.path.join(ROOT, "dataset",  "adult.csv")
CLN_PATH = os.path.join(ROOT, "outputs",  "cleaned_adult.csv")
FE_PATH  = os.path.join(ROOT, "outputs",  "featured_adult.csv")
FE_DIR   = os.path.join(ROOT, "outputs",  "after_feature_engineering")
NB_PATH  = os.path.join(ROOT, "notebooks","data_analysis.ipynb")

SEP = "=" * 60
print(SEP)
print("  PHASE 2 — FEATURE ENGINEERING VERIFICATION")
print(SEP)

# ── 1. Load datasets ──────────────────────────────────────────────────────────
df_raw  = pd.read_csv(RAW_PATH)
df_cln  = pd.read_csv(CLN_PATH)
df_feat = pd.read_csv(FE_PATH)

# ── 2. Dataset dimensions ─────────────────────────────────────────────────────
print("\n  DATASET DIMENSIONS")
print(f"  Original (dataset/adult.csv)         : {df_raw.shape}")
print(f"  Cleaned  (outputs/cleaned_adult.csv) : {df_cln.shape}")
print(f"  Featured (outputs/featured_adult.csv): {df_feat.shape}")
print(f"  Rows unchanged after FE              : {df_feat.shape[0] == df_cln.shape[0]}")
print(f"  Columns added by FE                  : {df_feat.shape[1] - df_cln.shape[1]}")

# ── 3. Original CSV integrity ─────────────────────────────────────────────────
print("\n  ORIGINAL CSV INTEGRITY")
q_raw = sum((df_raw[c].astype(str).str.strip() == "?").sum() for c in df_raw.columns)
print(f"  Shape        : {df_raw.shape}  expected (48842, 15)")
print(f"  ? count      : {q_raw}  expected 6465")
print(f"  NaN          : {df_raw.isnull().sum().sum()}")
print(f"  Hyphens kept : {any('-' in c for c in df_raw.columns)}")

# ── 4. cleaned_adult.csv integrity ───────────────────────────────────────────
print("\n  CLEANED CSV INTEGRITY")
print(f"  Shape  : {df_cln.shape}  expected (48789, 15)")
print(f"  NaN    : {df_cln.isnull().sum().sum()}")
print(f"  Dupes  : {df_cln.duplicated().sum()}")
print(f"  New FE columns in cleaned CSV : {[c for c in ['Age_Group','Work_Hours_Category','Capital_Gain_Indicator'] if c in df_cln.columns]}  (expected [])")

# ── 5. Feature verification ───────────────────────────────────────────────────
print("\n  FEATURE VERIFICATION")

# Age_Group
ag = df_feat["Age_Group"]
print("\n  Age_Group:")
print(f"    dtype   : {ag.dtype}")
print(f"    nulls   : {ag.isnull().sum()}")
print(f"    unique  : {sorted(ag.dropna().unique().tolist())}")
vc = ag.value_counts()
for cat in ["Young Adult", "Adult", "Middle Aged", "Senior"]:
    cnt = vc.get(cat, 0)
    pct = cnt / len(df_feat) * 100
    print(f"    {cat:<14}: {cnt:>6,}  ({pct:.1f}%)")

# Cross-check: age ranges correct
df_feat_check = df_feat.copy()
print(f"    Age 17–29 all Young Adult : {(df_feat_check[df_feat_check['age'] <= 29]['Age_Group'] == 'Young Adult').all()}")
print(f"    Age 30–44 all Adult       : {(df_feat_check[(df_feat_check['age'] >= 30) & (df_feat_check['age'] <= 44)]['Age_Group'] == 'Adult').all()}")
print(f"    Age 45–59 all Middle Aged : {(df_feat_check[(df_feat_check['age'] >= 45) & (df_feat_check['age'] <= 59)]['Age_Group'] == 'Middle Aged').all()}")
print(f"    Age 60+   all Senior      : {(df_feat_check[df_feat_check['age'] >= 60]['Age_Group'] == 'Senior').all()}")

# Work_Hours_Category
wh = df_feat["Work_Hours_Category"]
print("\n  Work_Hours_Category:")
print(f"    dtype   : {wh.dtype}")
print(f"    nulls   : {wh.isnull().sum()}")
print(f"    unique  : {sorted(wh.dropna().unique().tolist())}")
vc2 = wh.value_counts()
for cat in ["Part-time", "Full-time", "Overtime"]:
    cnt = vc2.get(cat, 0)
    pct = cnt / len(df_feat) * 100
    print(f"    {cat:<12}: {cnt:>6,}  ({pct:.1f}%)")

# Cross-check hours ranges
print(f"    HPW 1–34  all Part-time  : {(df_feat_check[df_feat_check['hours_per_week'] <= 34]['Work_Hours_Category'] == 'Part-time').all()}")
print(f"    HPW 35–44 all Full-time  : {(df_feat_check[(df_feat_check['hours_per_week'] >= 35) & (df_feat_check['hours_per_week'] <= 44)]['Work_Hours_Category'] == 'Full-time').all()}")
print(f"    HPW 45+   all Overtime   : {(df_feat_check[df_feat_check['hours_per_week'] >= 45]['Work_Hours_Category'] == 'Overtime').all()}")

# Capital_Gain_Indicator
cgi = df_feat["Capital_Gain_Indicator"]
print("\n  Capital_Gain_Indicator:")
print(f"    dtype   : {cgi.dtype}")
print(f"    nulls   : {cgi.isnull().sum()}")
print(f"    unique  : {sorted(cgi.unique().tolist())}")
vc3 = cgi.value_counts().sort_index()
for val in [0, 1]:
    cnt = vc3.get(val, 0)
    pct = cnt / len(df_feat) * 100
    print(f"    {val}       : {cnt:>6,}  ({pct:.1f}%)")
# Cross-check: indicator correct
print(f"    All CG>0 → 1    : {(df_feat_check[df_feat_check['capital_gain'] > 0]['Capital_Gain_Indicator'] == 1).all()}")
print(f"    All CG=0 → 0    : {(df_feat_check[df_feat_check['capital_gain'] == 0]['Capital_Gain_Indicator'] == 0).all()}")

# ── 6. Charts ─────────────────────────────────────────────────────────────────
print("\n  CHARTS (outputs/after_feature_engineering/)")
expected_charts = [
    "01_age_group.png",
    "02_work_hours_category.png",
    "03_capital_gain_indicator.png",
    "04_age_group_x_work_hours_income_heatmap.png",
]
for ch in expected_charts:
    fp   = os.path.join(FE_DIR, ch)
    ok   = os.path.exists(fp)
    size = os.path.getsize(fp) // 1024 if ok else 0
    print(f"  {'OK' if ok else 'MISSING':6}  {ch}  ({size} KB)")

# ── 7. Notebook state ─────────────────────────────────────────────────────────
print("\n  NOTEBOOK STATE")
with open(NB_PATH, "r", encoding="utf-8") as f:
    nb = json.load(f)
code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
max_ec     = max((c.get("execution_count") or 0) for c in code_cells)
errors     = sum(1 for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error")
print(f"  Total code cells    : {len(code_cells)}")
print(f"  Max execution count : {max_ec}")
print(f"  Error outputs       : {errors}")

print()
print(SEP)
print("  VERIFICATION COMPLETE")
print(SEP)
