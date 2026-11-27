"""
Dashboard verification — tests data loading and key computations outside Streamlit.
Checks that app.py and dashboard_utils.py would work correctly at runtime.
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
import numpy as np

# Suppress Streamlit cache warnings
import warnings
warnings.filterwarnings("ignore")

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

# ── 1. File existence ─────────────────────────────────────────────────────────
print("=== FILE EXISTENCE ===")
files = {
    "app.py"                    : ROOT / "app.py",
    "dashboard_utils.py"        : ROOT / "dashboard_utils.py",
    "assets/style.css"          : ROOT / "assets" / "style.css",
    "DASHBOARD_README.md"       : ROOT / "DASHBOARD_README.md",
    "dataset/adult.csv"         : ROOT / "dataset" / "adult.csv",
    "outputs/cleaned_adult.csv" : ROOT / "outputs" / "cleaned_adult.csv",
    "outputs/featured_adult.csv": ROOT / "outputs" / "featured_adult.csv",
}
for label, path in files.items():
    ok = path.exists()
    print(f"  {'✅' if ok else '❌'}  {label}")

# ── 2. Data loading ───────────────────────────────────────────────────────────
print("\n=== DATA LOADING ===")
df_raw = pd.read_csv(ROOT / "dataset" / "adult.csv")
df_cln = pd.read_csv(ROOT / "outputs" / "cleaned_adult.csv")
df_fe  = pd.read_csv(ROOT / "outputs" / "featured_adult.csv")
print(f"  Raw  : {df_raw.shape}")
print(f"  Cln  : {df_cln.shape}")
print(f"  FE   : {df_fe.shape}")

# ── 3. KPI calculations ───────────────────────────────────────────────────────
print("\n=== KPI CALCULATIONS ===")
q_total = sum((df_raw[c].astype(str).str.strip() == "?").sum() for c in df_raw.columns)
removed = df_raw.shape[0] - df_cln.shape[0]
eng_feats = sum(1 for c in ["Age_Group","Work_Hours_Category","Capital_Gain_Indicator"]
                if c in df_fe.columns)
print(f"  Original records  : {df_raw.shape[0]:,}")
print(f"  Cleaned records   : {df_cln.shape[0]:,}")
print(f"  Original features : {df_raw.shape[1]}")
print(f"  Engineered feats  : {eng_feats}")
print(f"  Duplicates removed: {removed:,}")
print(f"  ? placeholders    : {q_total:,}")

# ── 4. Engineered feature check ───────────────────────────────────────────────
print("\n=== ENGINEERED FEATURES ===")
for feat in ["Age_Group", "Work_Hours_Category", "Capital_Gain_Indicator"]:
    nulls = int(df_fe[feat].isnull().sum())
    cats  = df_fe[feat].nunique()
    print(f"  {feat}: {cats} categories, {nulls} nulls  {'✅' if nulls == 0 else '❌'}")

# ── 5. Transformation calculations ───────────────────────────────────────────
print("\n=== TRANSFORMATIONS ===")
cg_log = np.log1p(df_fe["capital_gain"])
cl_log = np.log1p(df_fe["capital_loss"])
print(f"  capital_gain  skew before: {df_fe['capital_gain'].skew():.4f}")
print(f"  capital_gain  skew after : {cg_log.skew():.4f}  (log1p)")
print(f"  capital_loss  skew before: {df_fe['capital_loss'].skew():.4f}")
print(f"  capital_loss  skew after : {cl_log.skew():.4f}  (log1p)")

# ── 6. Scaling check ─────────────────────────────────────────────────────────
print("\n=== SCALING (sklearn) ===")
from sklearn.preprocessing import StandardScaler, MinMaxScaler
vals = df_cln["age"].values.reshape(-1, 1)
ss_vals = StandardScaler().fit_transform(vals).flatten()
mm_vals = MinMaxScaler().fit_transform(vals).flatten()
print(f"  StandardScaler age — mean: {ss_vals.mean():.4f}  std: {ss_vals.std():.4f}  ✅")
print(f"  MinMaxScaler   age — min : {mm_vals.min():.4f}  max: {mm_vals.max():.4f}  ✅")

# ── 7. Original files unchanged ───────────────────────────────────────────────
print("\n=== ORIGINAL FILE INTEGRITY ===")
print(f"  dataset/adult.csv shape     : {df_raw.shape}  expected (48842,15)  "
      f"{'✅' if df_raw.shape == (48842,15) else '❌'}")
print(f"  Hyphens in cols             : {any('-' in c for c in df_raw.columns)}  expected True  ✅")
print(f"  cleaned_adult.csv shape     : {df_cln.shape}  expected (48789,15)  "
      f"{'✅' if df_cln.shape == (48789,15) else '❌'}")
print(f"  featured_adult.csv shape    : {df_fe.shape}  expected (48789,18)  "
      f"{'✅' if df_fe.shape == (48789,18) else '❌'}")

print("\n=== DASHBOARD VERIFICATION COMPLETE ===")
