"""
Verification script — run after notebook execution to audit all outputs.
"""
import os
import pandas as pd

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# ── 1. Original dataset ──────────────────────────────────────────────────────
raw_path = os.path.join(PROJECT_ROOT, 'dataset', 'adult.csv')
df_raw = pd.read_csv(raw_path)
print('=== ORIGINAL DATASET ===')
print(f'  Shape          : {df_raw.shape[0]:,} rows × {df_raw.shape[1]} columns')
print(f'  NaN values     : {df_raw.isnull().sum().sum()}')
q_total = sum((df_raw[c].astype(str).str.strip() == '?').sum() for c in df_raw.columns)
print(f'  "?" values     : {q_total:,}')
print(f'  Duplicates     : {df_raw.duplicated().sum():,}')
print(f'  Columns        : {df_raw.columns.tolist()}')
print()

# ── 2. Cleaned dataset ───────────────────────────────────────────────────────
cleaned_path = os.path.join(PROJECT_ROOT, 'outputs', 'cleaned_adult.csv')
if os.path.exists(cleaned_path):
    df_clean = pd.read_csv(cleaned_path)
    print('=== CLEANED DATASET ===')
    print(f'  Shape          : {df_clean.shape[0]:,} rows × {df_clean.shape[1]} columns')
    print(f'  NaN values     : {df_clean.isnull().sum().sum()}')
    q_clean = sum((df_clean[c].astype(str).str.strip() == '?').sum() for c in df_clean.columns)
    print(f'  "?" remaining  : {q_clean}')
    print(f'  Duplicates     : {df_clean.duplicated().sum()}')
    print(f'  Columns        : {df_clean.columns.tolist()}')
    print(f'  income values  : {df_clean["income"].unique().tolist()}')
else:
    print('  ERROR: cleaned_adult.csv NOT FOUND')
print()

# ── 3. Output charts ─────────────────────────────────────────────────────────
dir_before = os.path.join(PROJECT_ROOT, 'outputs', 'before_cleaning')
dir_after  = os.path.join(PROJECT_ROOT, 'outputs', 'after_cleaning')

before_charts = sorted(os.listdir(dir_before)) if os.path.isdir(dir_before) else []
after_charts  = sorted(os.listdir(dir_after))  if os.path.isdir(dir_after)  else []

print('=== CHARTS ===')
print(f'  before_cleaning ({len(before_charts)} files):')
for f in before_charts:
    size_kb = os.path.getsize(os.path.join(dir_before, f)) // 1024
    print(f'    {f}  ({size_kb} KB)')

print(f'  after_cleaning ({len(after_charts)} files):')
for f in after_charts:
    size_kb = os.path.getsize(os.path.join(dir_after, f)) // 1024
    print(f'    {f}  ({size_kb} KB)')
print()

# ── 4. Required files ────────────────────────────────────────────────────────
print('=== REQUIRED FILES ===')
required_files = [
    'notebooks/data_analysis.ipynb',
    'README.md',
    'requirements.txt',
    'outputs/cleaned_adult.csv',
    'dataset/adult.csv',
]
for rel_path in required_files:
    full_path = os.path.join(PROJECT_ROOT, rel_path)
    exists = os.path.exists(full_path)
    size_kb = os.path.getsize(full_path) // 1024 if exists else 0
    print(f'  {"OK" if exists else "MISSING":6}  {rel_path}  ({size_kb} KB)')
print()

# ── 5. University requirements ───────────────────────────────────────────────
print('=== UNIVERSITY REQUIREMENTS ===')
print(f'  Rows >= 30,000  : {"PASS" if df_raw.shape[0] >= 30000 else "FAIL"}  ({df_raw.shape[0]:,})')
print(f'  Columns >= 10   : {"PASS" if df_raw.shape[1] >= 10 else "FAIL"}  ({df_raw.shape[1]})')
print()

print('=== VERIFICATION COMPLETE ===')
