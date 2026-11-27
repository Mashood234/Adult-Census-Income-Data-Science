"""
Independent Academic Audit Script
Adult Census Income Data Science Project
Read-only: does not modify any project file.
"""

import os, sys
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RAW_PATH     = os.path.join(PROJECT_ROOT, 'dataset',  'adult.csv')
CLEAN_PATH   = os.path.join(PROJECT_ROOT, 'outputs',  'cleaned_adult.csv')
DIR_BEFORE   = os.path.join(PROJECT_ROOT, 'outputs',  'before_cleaning')
DIR_AFTER    = os.path.join(PROJECT_ROOT, 'outputs',  'after_cleaning')

SEP = '=' * 72

# ─────────────────────────────────────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────────────────────────────────────
df_raw   = pd.read_csv(RAW_PATH)
df_clean = pd.read_csv(CLEAN_PATH)

print(SEP)
print('  ADULT CENSUS INCOME — INDEPENDENT ACADEMIC AUDIT')
print(SEP)

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 1: EXACT ROW COUNT DISCREPANCY
# 52 known duplicates + 1 extra = 53 total rows removed
# ─────────────────────────────────────────────────────────────────────────────
print('\n[AUDIT 1] ROW COUNT DISCREPANCY')
print('-' * 50)
raw_rows   = df_raw.shape[0]
clean_rows = df_clean.shape[0]
removed    = raw_rows - clean_rows
print(f'  Raw rows              : {raw_rows:,}')
print(f'  Cleaned rows          : {clean_rows:,}')
print(f'  Total rows removed    : {removed:,}')

# How many duplicates in raw?
dup_mask_raw = df_raw.duplicated(keep='first')
dup_count    = dup_mask_raw.sum()
print(f'  Exact duplicates in raw (keep=first) : {dup_count:,}')

# Simulate cleaning on a copy to understand the extra removal
df_sim = df_raw.copy(deep=True)
df_sim.columns = df_sim.columns.str.strip().str.replace('-', '_', regex=False)
df_sim = df_sim.replace('?', np.nan)
# strip whitespace
for col in df_sim.select_dtypes('object').columns:
    df_sim[col] = df_sim[col].str.strip()
# impute
for col in ['workclass', 'occupation', 'native_country']:
    df_sim[col] = df_sim[col].fillna(df_sim[col].mode()[0])
# dedup
before_dedup = len(df_sim)
df_sim = df_sim.drop_duplicates()
after_dedup  = len(df_sim)
removed_dedup = before_dedup - after_dedup
print(f'\n  Simulation after whitespace-strip + imputation:')
print(f'    Rows before drop_duplicates : {before_dedup:,}')
print(f'    Rows after  drop_duplicates : {after_dedup:,}')
print(f'    Rows removed by dedup       : {removed_dedup:,}')

# Find rows that became duplicates ONLY after imputation/whitespace strip
# (were not duplicates in original)
df_raw_stripped = df_raw.copy()
df_raw_stripped.columns = df_raw_stripped.columns.str.replace('-', '_', regex=False)
for col in df_raw_stripped.select_dtypes('object').columns:
    df_raw_stripped[col] = df_raw_stripped[col].str.strip()

originally_dup  = df_raw_stripped.duplicated(keep='first').sum()
after_impute_dup = df_sim.duplicated(keep='first').sum()  # should be 0 after drop

# How many rows were NOT duplicates before imputation but became dups after?
df_before_impute = df_raw.copy()
df_before_impute.columns = df_before_impute.columns.str.replace('-', '_', regex=False)
for col in df_before_impute.select_dtypes('object').columns:
    df_before_impute[col] = df_before_impute[col].str.strip()
orig_dup_count = df_before_impute.duplicated(keep='first').sum()

df_after_impute = df_before_impute.copy()
for col in ['workclass', 'occupation', 'native_country']:
    df_after_impute[col] = df_after_impute[col].fillna(df_after_impute[col].mode()[0])
post_impute_dup = df_after_impute.duplicated(keep='first').sum()

new_dups_from_imputation = post_impute_dup - orig_dup_count
print(f'\n  Duplicates before imputation (after strip): {orig_dup_count:,}')
print(f'  Duplicates after  imputation              : {post_impute_dup:,}')
print(f'  New duplicates created by imputation      : {new_dups_from_imputation:,}')

if new_dups_from_imputation > 0:
    # Show sample rows that became duplicates post-imputation
    before_mask = ~df_before_impute.duplicated(keep=False)
    after_mask  =  df_after_impute.duplicated(keep=False)
    new_dup_rows = df_after_impute[~before_mask & after_mask]
    print(f'\n  Sample rows that became duplicates after imputation:')
    print(new_dup_rows.head(4).to_string())

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 2: EXACT '?' PLACEHOLDER COUNTS
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 2] EXACT "?" PLACEHOLDER COUNTS')
print('-' * 50)
q_per_col = {}
for col in df_raw.columns:
    n = (df_raw[col].astype(str).str.strip() == '?').sum()
    if n > 0:
        q_per_col[col] = n

total_q = sum(q_per_col.values())
print(f'  Total "?" entries : {total_q:,}')
for col, cnt in q_per_col.items():
    pct = cnt / len(df_raw) * 100
    print(f'    {col:<25} : {cnt:>5,}  ({pct:.2f}%)')

# Check whether ? rows in workclass and occupation overlap
wc_q_idx  = df_raw[df_raw['workclass'].astype(str).str.strip() == '?'].index
occ_q_idx = df_raw[df_raw['occupation'].astype(str).str.strip() == '?'].index
overlap   = wc_q_idx.intersection(occ_q_idx)
print(f'\n  workclass "?" indices   : {len(wc_q_idx):,}')
print(f'  occupation "?" indices  : {len(occ_q_idx):,}')
print(f'  Both missing same row   : {len(overlap):,}')
wc_only  = len(wc_q_idx) - len(overlap)
occ_only = len(occ_q_idx) - len(overlap)
print(f'  workclass-only missing  : {wc_only}')
print(f'  occupation-only missing : {occ_only}')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 3: MODE IMPUTATION APPROPRIATENESS
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 3] MODE IMPUTATION STATISTICAL APPROPRIATENESS')
print('-' * 50)

for col_raw, col_clean in [('workclass','workclass'), ('occupation','occupation'), ('native-country','native_country')]:
    # value counts on non-missing
    series_raw = df_raw[col_raw]
    non_missing = series_raw[series_raw.astype(str).str.strip() != '?']
    vc = non_missing.value_counts()
    mode_val    = vc.index[0]
    mode_count  = vc.iloc[0]
    mode_pct    = mode_count / len(non_missing) * 100
    second_val  = vc.index[1]
    second_pct  = vc.iloc[1] / len(non_missing) * 100
    missing_pct = (series_raw.astype(str).str.strip() == '?').sum() / len(df_raw) * 100

    print(f'\n  Column: {col_raw}')
    print(f'    Missing % (?)     : {missing_pct:.2f}%')
    print(f'    Mode              : "{mode_val}"  ({mode_pct:.1f}% of non-missing)')
    print(f'    2nd most common   : "{second_val}"  ({second_pct:.1f}%)')
    print(f'    Dominant category : {"YES — mode imputation defensible" if mode_pct > 40 else "NO — mode biases toward one category heavily"}')
    print(f'    Total categories  : {vc.shape[0]}')

    # Check if missing rows have a different income profile
    missing_idx = df_raw[df_raw[col_raw].astype(str).str.strip() == '?'].index
    if 'income' in df_raw.columns:
        income_all     = (df_raw['income'] == '>50K').mean() * 100
        income_missing = (df_raw.loc[missing_idx, 'income'] == '>50K').mean() * 100
        print(f'    >50K in full dataset  : {income_all:.1f}%')
        print(f'    >50K among ? rows     : {income_missing:.1f}%')
        bias = abs(income_all - income_missing)
        print(f'    Income distribution bias : {bias:.1f} pp  {"⚠ Notable" if bias > 3 else "✓ Minimal"}')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 4: TARGET VARIABLE NOT SCALED
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 4] TARGET VARIABLE SCALING CHECK')
print('-' * 50)

# Check cleaned CSV columns
target_cols = [c for c in df_clean.columns if 'income' in c.lower()]
print(f'  Income-related columns in cleaned CSV: {target_cols}')

# The cleaned CSV is saved BEFORE scaling (scaling adds cols to df in memory)
# Check no _std or _minmax suffix on income
scaled_income_cols = [c for c in df_clean.columns if 'income' in c.lower() and ('_std' in c or '_minmax' in c)]
print(f'  Scaled income columns in cleaned CSV : {scaled_income_cols if scaled_income_cols else "None — CORRECT"}')

# Check notebook code directly
print('\n  Checking notebook code for scale_cols definition...')
nb_path = os.path.join(PROJECT_ROOT, 'notebooks', 'data_analysis.ipynb')
with open(nb_path, 'r', encoding='utf-8') as f:
    nb_text = f.read()

if "'income'" in nb_text and 'scale_cols' in nb_text:
    # Find the scale_cols definition
    import re
    scale_match = re.search(r"scale_cols\s*=\s*\[([^\]]+)\]", nb_text)
    if scale_match:
        print(f'  scale_cols defined as: [{scale_match.group(1).strip()}]')
        if 'income' in scale_match.group(1):
            print('  ⚠ WARNING: income appears in scale_cols!')
        else:
            print('  ✓ income NOT in scale_cols')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 5: ENCODING CORRECTNESS
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 5] ENCODING CORRECTNESS')
print('-' * 50)

# 5a. Binary encoding of income
print('\n  5a. income binary encoding (cleaned CSV):')
income_vals = df_clean['income'].value_counts()
print(f'    income column unique values: {df_clean["income"].unique().tolist()}')
print(f'    Count <=50K : {income_vals.get("<=50K", 0):,}')
print(f'    Count >50K  : {income_vals.get(">50K", 0):,}')
print(f'    Status: {"✓ Preserved as string labels in cleaned CSV (encoded separately in notebook)" if df_clean["income"].dtype == object else "⚠ Already numeric in cleaned CSV"}')

# 5b. Gender in cleaned CSV
print('\n  5b. gender column (cleaned CSV):')
print(f'    Unique values : {sorted(df_clean["gender"].unique().tolist())}')
print(f'    Dtype         : {df_clean["gender"].dtype}')

# 5c. OHE columns — check in notebook output whether income was OHE'd
# The df_encoded is a local variable; we can verify by checking the notebook code
ohe_target_check = re.findall(r"ohe_cols\s*=\s*\[([^\]]+)\]", nb_text)
if ohe_target_check:
    ohe_def = ohe_target_check[0]
    print(f'\n  5c. OHE columns defined in notebook: [{ohe_def.strip()}]')
    if 'income' in ohe_def:
        print('    ⚠ WARNING: income included in OHE!')
    else:
        print('    ✓ income NOT in OHE columns')
    if 'gender' in ohe_def:
        print('    ⚠ NOTE: gender also in OHE (should be binary-encoded separately)')
    else:
        print('    ✓ gender handled separately (binary mapping)')

# 5d. Check income_encoded map correctness in notebook
enc_match = re.search(r"income_encoded.*?map\(\{([^\}]+)\}", nb_text, re.DOTALL)
if enc_match:
    print(f'\n  5d. income encoding map: {{{enc_match.group(1).strip()}}}')

gender_match = re.search(r"gender_encoded.*?map\(\{([^\}]+)\}", nb_text, re.DOTALL)
if gender_match:
    print(f'  5e. gender encoding map: {{{gender_match.group(1).strip()}}}')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 6: EDA COMPARABILITY — BEFORE VS AFTER
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 6] EDA COMPARABILITY: BEFORE vs AFTER')
print('-' * 50)

# Population sizes
print(f'  Before cleaning population : {len(df_raw):,} rows (raw)')
print(f'  After  cleaning population : {len(df_clean):,} rows (cleaned)')
print(f'  Difference                 : {len(df_raw) - len(df_clean):,} rows ({(len(df_raw)-len(df_clean))/len(df_raw)*100:.3f}%)')

# Income distribution comparison
raw_income_pct   = df_raw['income'].value_counts(normalize=True) * 100
clean_income_pct = df_clean['income'].value_counts(normalize=True) * 100
print(f'\n  Income distribution comparison:')
for label in ['<=50K', '>50K']:
    before_p = raw_income_pct.get(label, 0)
    after_p  = clean_income_pct.get(label, 0)
    shift    = abs(before_p - after_p)
    print(f'    {label:6s} : before={before_p:.2f}%  after={after_p:.2f}%  shift={shift:.3f} pp')

# Age statistics comparison
raw_age   = df_raw['age']
clean_age = df_clean['age']
print(f'\n  Age distribution comparison:')
print(f'    Mean  : before={raw_age.mean():.2f}  after={clean_age.mean():.2f}')
print(f'    Median: before={raw_age.median():.1f}  after={clean_age.median():.1f}')
print(f'    Std   : before={raw_age.std():.2f}  after={clean_age.std():.2f}')

# Column name differences (before uses hyphenated, after uses underscore)
raw_cols   = set(df_raw.columns)
clean_cols = set(df_clean.columns)
print(f'\n  Raw columns    : {sorted(raw_cols)}')
print(f'  Cleaned columns: {sorted(clean_cols)}')
# Normalise for comparison
raw_norm   = set(c.replace('-','_') for c in raw_cols)
common     = raw_norm.intersection(clean_cols)
print(f'  Columns match (after name normalisation): {len(common)}/{len(raw_cols)}')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 7: CHART FILES VERIFICATION
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 7] CHART FILES AUDIT')
print('-' * 50)

expected_before = [
    '01_missing_value_heatmap.png',
    '02_missing_values_bar.png',
    '03_income_distribution.png',
    '04_age_distribution.png',
    '05_numerical_distributions.png',
    '06_boxplots_outliers.png',
    '07_categorical_distributions.png',
    '08_education_distribution.png',
    '09_gender_distribution.png',
    '10_workclass_distribution.png',
    '11_hours_per_week.png',
    '12_capital_gain_loss.png',
    '13_correlation_heatmap.png',
]
expected_after = [
    'scaling_comparison.png',
    '01_numerical_distributions_after.png',
    '02_boxplots_after.png',
    '03_income_distribution_after.png',
    '04_categorical_distributions_after.png',
    '05_correlation_heatmap_after.png',
    '06_row_count_comparison.png',
    '07_missing_values_comparison.png',
]

print('\n  before_cleaning charts:')
for fname in expected_before:
    fpath = os.path.join(DIR_BEFORE, fname)
    if os.path.exists(fpath):
        kb = os.path.getsize(fpath) // 1024
        status = '✓' if kb > 5 else '⚠ TOO SMALL'
        print(f'    {status}  {fname}  ({kb} KB)')
    else:
        print(f'    ✗ MISSING  {fname}')

print('\n  after_cleaning charts:')
for fname in expected_after:
    fpath = os.path.join(DIR_AFTER, fname)
    if os.path.exists(fpath):
        kb = os.path.getsize(fpath) // 1024
        status = '✓' if kb > 5 else '⚠ TOO SMALL'
        print(f'    {status}  {fname}  ({kb} KB)')
    else:
        print(f'    ✗ MISSING  {fname}')

# Check for unexpected files
actual_before = set(os.listdir(DIR_BEFORE))
actual_after  = set(os.listdir(DIR_AFTER))
extra_before  = actual_before - set(expected_before)
extra_after   = actual_after  - set(expected_after)
if extra_before: print(f'\n  Unexpected files in before_cleaning: {extra_before}')
if extra_after:  print(f'  Unexpected files in after_cleaning:  {extra_after}')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 8: NOTEBOOK OUTPUT vs CODE FRESHNESS
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 8] NOTEBOOK OUTPUT FRESHNESS CHECK')
print('-' * 50)

import json
with open(nb_path, 'r', encoding='utf-8') as f:
    nb_json = json.load(f)

code_cells = [c for c in nb_json['cells'] if c['cell_type'] == 'code']
executed   = [c for c in code_cells if c.get('execution_count') is not None]
with_output = [c for c in code_cells if c.get('outputs')]
max_ec      = max((c.get('execution_count') or 0) for c in code_cells)

print(f'  Total code cells        : {len(code_cells)}')
print(f'  Cells with execution_count : {len(executed)}')
print(f'  Cells with outputs      : {len(with_output)}')
print(f'  Highest execution_count : {max_ec}')
print(f'  Sequential (1..{max_ec})  : {"✓ Yes" if len(executed) == max_ec else "⚠ No — gaps exist"}')

# Check for any error outputs
error_cells = []
for i, cell in enumerate(code_cells):
    for out in cell.get('outputs', []):
        if out.get('output_type') == 'error':
            error_cells.append((i+1, out.get('ename','?'), out.get('evalue','?')))

if error_cells:
    print(f'\n  ⚠ Cells with error outputs:')
    for cidx, ename, evalue in error_cells:
        print(f'    Cell {cidx}: {ename}: {evalue}')
else:
    print('\n  ✓ No error outputs in any cell')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 9: README AND REQUIREMENTS.TXT vs IMPLEMENTATION
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 9] README AND REQUIREMENTS.TXT AUDIT')
print('-' * 50)

req_path    = os.path.join(PROJECT_ROOT, 'requirements.txt')
readme_path = os.path.join(PROJECT_ROOT, 'README.md')

with open(req_path, 'r') as f:
    req_lines = [l.strip() for l in f if l.strip() and not l.startswith('#')]

print('  requirements.txt contents:')
for line in req_lines:
    print(f'    {line}')

# Check libraries actually used in notebook
used_imports = re.findall(r'import\s+([\w]+)', nb_text)
used_from    = re.findall(r'from\s+([\w]+)', nb_text)
used_all     = set(used_imports + used_from)
print(f'\n  Libraries imported in notebook: {sorted(used_all)}')

# Key libraries
needed = {'pandas', 'numpy', 'matplotlib', 'seaborn', 'sklearn'}
declared_in_req = set()
for line in req_lines:
    pkg = line.split('>=')[0].split('==')[0].replace('-','_').lower()
    declared_in_req.add(pkg)

print('\n  Critical library check:')
mapping = {'sklearn': 'scikit_learn', 'pandas': 'pandas', 'numpy': 'numpy',
           'matplotlib': 'matplotlib', 'seaborn': 'seaborn'}
for lib, pkg in mapping.items():
    in_nb  = lib in used_all
    in_req = any(pkg in r.lower().replace('-','_') for r in req_lines)
    print(f'    {lib:<15} used={in_nb}  in requirements={in_req}')

# README key sections check
with open(readme_path, 'r', encoding='utf-8') as f:
    readme_text = f.read()

sections = [
    'Dataset Information', 'Tools and Libraries', 'Project Workflow',
    'Data Cleaning', 'Feature Scaling', 'How to Run',
    'Key Findings', 'Folder Structure'
]
print('\n  README sections present:')
for sec in sections:
    present = sec.lower() in readme_text.lower()
    print(f'    {"✓" if present else "✗"}  {sec}')

# README row count claim
row_claims = re.findall(r'(\d[\d,]+)\s*rows?', readme_text)
print(f'\n  Row counts mentioned in README: {row_claims}')

# ─────────────────────────────────────────────────────────────────────────────
# AUDIT 10: ORIGINAL CSV INTEGRITY
# ─────────────────────────────────────────────────────────────────────────────
print(f'\n{SEP}')
print('[AUDIT 10] ORIGINAL CSV INTEGRITY')
print('-' * 50)

# Column names must have hyphens (original format)
orig_cols = df_raw.columns.tolist()
has_hyphens = any('-' in c for c in orig_cols)
print(f'  Original column names : {orig_cols}')
print(f'  Contains hyphens      : {has_hyphens}  (expected True)')

# No ? should have been replaced
q_check = sum((df_raw[c].astype(str).str.strip() == '?').sum() for c in df_raw.columns)
print(f'  "?" count in raw      : {q_check:,}  (expected 6,465)')

# No NaN in original (the dataset has no real NaN — only '?')
nan_check = df_raw.isnull().sum().sum()
print(f'  NaN in raw            : {nan_check}  (expected 0)')

# Shape
print(f'  Shape                 : {df_raw.shape}  (expected (48842, 15))')

# First row spot check
first = df_raw.iloc[0]
print(f'  First row age         : {first["age"]}  (expected 25)')
print(f'  First row income      : {first["income"]}  (expected <=50K)')

# File modification: check if file size is consistent
file_size = os.path.getsize(RAW_PATH)
print(f'  File size             : {file_size:,} bytes')

print(f'\n{SEP}')
print('  AUDIT COMPLETE')
print(SEP)
