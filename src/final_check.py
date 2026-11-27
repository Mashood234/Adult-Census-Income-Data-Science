"""
Final verification after the two documentation changes.
Read-only. Checks notebook structure, charts, original CSV.
"""
import json, os
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# ── Notebook structure ────────────────────────────────────────────────────────
nb_path = os.path.join(ROOT, 'notebooks', 'data_analysis.ipynb')
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

code_cells = [c for c in nb['cells'] if c['cell_type'] == 'code']
md_cells   = [c for c in nb['cells'] if c['cell_type'] == 'markdown']
max_ec     = max((c.get('execution_count') or 0) for c in code_cells)
exec_list  = [c.get('execution_count') for c in code_cells]
sequential = exec_list == list(range(1, max_ec + 1))
error_n    = sum(1 for c in code_cells
                 for o in c.get('outputs', [])
                 if o.get('output_type') == 'error')
output_n   = sum(1 for c in code_cells if c.get('outputs'))

print('=== NOTEBOOK ===')
print(f'  Code cells          : {len(code_cells)}  (expected 62)')
print(f'  Max execution_count : {max_ec}  (expected 62)')
print(f'  Sequential 1..62    : {sequential}')
print(f'  Cells with outputs  : {output_n}  (expected 60)')
print(f'  Error outputs       : {error_n}  (expected 0)')

# ── Phase 3.5 markdown content ────────────────────────────────────────────────
phase35 = ''
for c in md_cells:
    src = ''.join(c.get('source', []))
    if '3.5' in src and 'Handle Missing' in src:
        phase35 = src
        break

print()
print('=== PHASE 3.5 MARKDOWN ===')
print(f'  Academic note present  : {"Academic note on imputation limitations" in phase35}')
print(f'  9.5% figure present    : {"9.5%" in phase35}')
print(f'  Unknown category note  : {"Unknown" in phase35}')
print(f'  Original rationale kept: {"Dropping ~6% of rows" in phase35}')
print()
# Print the full section for manual review
print('  Full Phase 3.5 source:')
for line in phase35.split('\n'):
    print(f'    {line}')

# ── Code cells unchanged check ────────────────────────────────────────────────
# The fillna cell should still use the correct pandas 3.x syntax
fillna_found = False
for c in code_cells:
    src = ''.join(c.get('source', []))
    if 'cols_with_missing' in src and 'fillna' in src:
        fillna_found = True
        has_inplace = 'inplace=True' in src
        has_correct = 'df[col] = df[col].fillna' in src
        print('=== CODE CELL INTEGRITY (Phase 3.5 code) ===')
        print(f'  fillna cell found       : True')
        print(f'  inplace=True (bad)      : {has_inplace}  (expected False)')
        print(f'  df[col] = fillna (good) : {has_correct}  (expected True)')
        break

# ── Charts ────────────────────────────────────────────────────────────────────
dir_b = os.path.join(ROOT, 'outputs', 'before_cleaning')
dir_a = os.path.join(ROOT, 'outputs', 'after_cleaning')
before_files = sorted(os.listdir(dir_b))
after_files  = sorted(os.listdir(dir_a))

print()
print('=== CHARTS ===')
print(f'  before_cleaning : {len(before_files)} files  (expected 13)')
print(f'  after_cleaning  : {len(after_files)} files   (expected 8)')
all_present = (len(before_files) == 13 and len(after_files) == 8)
print(f'  All 21 present  : {all_present}')

# ── Original CSV ──────────────────────────────────────────────────────────────
raw_path = os.path.join(ROOT, 'dataset', 'adult.csv')
df_raw   = pd.read_csv(raw_path)
q_count  = sum((df_raw[c].astype(str).str.strip() == '?').sum() for c in df_raw.columns)
has_hyphens = any('-' in c for c in df_raw.columns)

print()
print('=== ORIGINAL CSV ===')
print(f'  Shape        : {df_raw.shape}  (expected (48842, 15))')
print(f'  ? count      : {q_count}  (expected 6465)')
print(f'  Has hyphens  : {has_hyphens}  (expected True)')
print(f'  NaN total    : {df_raw.isnull().sum().sum()}  (expected 0)')

# ── README ────────────────────────────────────────────────────────────────────
readme_path = os.path.join(ROOT, 'README.md')
with open(readme_path, 'r', encoding='utf-8') as f:
    readme = f.read()

print()
print('=== README ===')
print(f'  Rows 48,842 present       : {"48,842" in readme}')
print(f'  Cleaned Rows 48,789       : {"48,789" in readme}')
print(f'  53 rows mention           : {"53 rows" in readme}')
print(f'  whitespace normalisation  : {"whitespace" in readme}')

print()
print('=== ALL CHECKS COMPLETE ===')
