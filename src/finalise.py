"""
Phase 11 — Final QA + Copy notebook to Adult_Income_Data_Science_Final.ipynb
Verify all deliverables. Read-only except for the notebook copy.
"""
import os, json, shutil
import pandas as pd

ROOT     = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC_NB   = os.path.join(ROOT, 'notebooks', 'data_analysis.ipynb')
DEST_NB  = os.path.join(ROOT, 'notebooks', 'Adult_Income_Data_Science_Final.ipynb')
DOCX     = os.path.join(ROOT, 'Adult_Income_Data_Science_Report.docx')
RAW_CSV  = os.path.join(ROOT, 'dataset', 'adult.csv')
CLN_CSV  = os.path.join(ROOT, 'outputs', 'cleaned_adult.csv')
FE_CSV   = os.path.join(ROOT, 'outputs', 'featured_adult.csv')

SEP = '=' * 70

# ── 1. Copy notebook ──────────────────────────────────────────────────────────
shutil.copy2(SRC_NB, DEST_NB)
print(f'Final notebook copied → {DEST_NB}')

# ── 2. Notebook QA ───────────────────────────────────────────────────────────
print()
print(SEP)
print('  NOTEBOOK QA')
print(SEP)

with open(SRC_NB, 'r', encoding='utf-8') as f:
    nb = json.load(f)

code_cells = [c for c in nb['cells'] if c['cell_type'] == 'code']
md_cells   = [c for c in nb['cells'] if c['cell_type'] == 'markdown']
max_ec     = max((c.get('execution_count') or 0) for c in code_cells)
exec_list  = [c.get('execution_count') for c in code_cells]
sequential = exec_list == list(range(1, max_ec + 1))
errors     = sum(1 for c in code_cells for o in c.get('outputs', [])
                 if o.get('output_type') == 'error')
with_output = sum(1 for c in code_cells if c.get('outputs'))

print(f'  Code cells          : {len(code_cells)}')
print(f'  Markdown cells      : {len(md_cells)}')
print(f'  Max exec count      : {max_ec}')
print(f'  Sequential 1..{max_ec}  : {sequential}')
print(f'  Cells with outputs  : {with_output}')
print(f'  Error outputs       : {errors}  {"✅" if errors == 0 else "❌"}')

# Key section presence
key_sections = {
    'Phase 1 — Dataset Inspection'      : 'Phase 1',
    'Phase 2 — EDA Before Cleaning'     : 'Phase 2',
    'Phase 3 — Data Cleaning'           : 'Phase 3',
    'Phase 4 — Data Preprocessing'      : 'Phase 4',
    'Phase 5 — EDA After Cleaning'      : 'Phase 5',
    'Phase 6 — Before and After'        : 'Phase 6',
    'Phase 7 — Final Conclusion'        : 'Phase 7',
    'Phase 8 — Feature Engineering'     : 'Phase 8',
    'Phase 9 — Outlier Analysis'        : 'Phase 9',
    'Phase 10 — Mathematical Transform' : 'Phase 10',
    'Phase 11 — EDA-I Enhancements'     : 'Phase 11',
    'Phase 12 — EDA-II'                 : 'Phase 12',
    'Phase 13 — Comparative Analysis'   : 'Phase 13',
    'Phase 14 — Final Summary'          : 'Phase 14',
}
nb_text = json.dumps(nb)
print()
print('  Section presence:')
for label, keyword in key_sections.items():
    present = keyword in nb_text
    print(f'  {"✅" if present else "❌"}  {label}')

# ── 3. Dataset QA ─────────────────────────────────────────────────────────────
print()
print(SEP)
print('  DATASET QA')
print(SEP)

df_raw  = pd.read_csv(RAW_CSV)
df_cln  = pd.read_csv(CLN_CSV)
df_feat = pd.read_csv(FE_CSV)

q_raw = sum((df_raw[c].astype(str).str.strip() == '?').sum() for c in df_raw.columns)
print(f'  Original  : {df_raw.shape}  NaN={df_raw.isnull().sum().sum()}  ?={q_raw}  hyphens={any("-" in c for c in df_raw.columns)}')
print(f'  Cleaned   : {df_cln.shape}  NaN={df_cln.isnull().sum().sum()}  dupes={df_cln.duplicated().sum()}')
print(f'  Featured  : {df_feat.shape}  cols={df_feat.columns.tolist()}')
print()
for feat in ['Age_Group', 'Work_Hours_Category', 'Capital_Gain_Indicator']:
    nulls = df_feat[feat].isnull().sum()
    print(f'  {feat:<30}: {df_feat[feat].nunique()} cats  {nulls} nulls  {"✅" if nulls == 0 else "❌"}')

# ── 4. Chart QA ───────────────────────────────────────────────────────────────
print()
print(SEP)
print('  CHART QA')
print(SEP)

chart_dirs = {
    'before_cleaning'          : os.path.join(ROOT, 'outputs', 'before_cleaning'),
    'after_cleaning'           : os.path.join(ROOT, 'outputs', 'after_cleaning'),
    'after_feature_engineering': os.path.join(ROOT, 'outputs', 'after_feature_engineering'),
    'after_transformation'     : os.path.join(ROOT, 'outputs', 'after_transformation'),
}
total = 0
for label, d in chart_dirs.items():
    files = [f for f in os.listdir(d) if f.endswith('.png')] if os.path.isdir(d) else []
    sizes = [os.path.getsize(os.path.join(d,f)) for f in files]
    min_ok = all(s > 10*1024 for s in sizes)
    total += len(files)
    print(f'  {label:<30}: {len(files)} charts  min_size_ok={min_ok}  {"✅" if min_ok and len(files)>0 else "❌"}')
print(f'  Total charts: {total}')

# ── 5. Report QA ──────────────────────────────────────────────────────────────
print()
print(SEP)
print('  WORD REPORT QA')
print(SEP)
if os.path.exists(DOCX):
    size_kb = os.path.getsize(DOCX) // 1024
    print(f'  File exists : {DOCX}')
    print(f'  Size        : {size_kb} KB')
    # Read sections using python-docx
    try:
        from docx import Document as DocxDoc
        d = DocxDoc(DOCX)
        headings = [p.text for p in d.paragraphs if p.style.name.startswith('Heading')]
        print(f'  Headings found ({len(headings)}):')
        for h in headings[:25]:
            print(f'    {h}')
        tables_n = len(d.tables)
        print(f'  Tables      : {tables_n}')
        print(f'  Paragraphs  : {len(d.paragraphs)}')
        req_headings = ['Introduction', 'Objectives', 'Dataset', 'Preprocessing',
                        'Outlier', 'EDA', 'Scaling', 'Transformation',
                        'Encoding', 'Feature Engineering', 'EDA-II',
                        'Comparative', 'Findings', 'Limitations', 'Conclusion', 'References']
        print()
        for rh in req_headings:
            found = any(rh.lower() in h.lower() for h in headings)
            print(f'  {"✅" if found else "⚠"} {rh}')
    except Exception as e:
        print(f'  Could not inspect DOCX: {e}')
else:
    print('  ❌ Report NOT found')

# ── 6. Deliverables checklist ─────────────────────────────────────────────────
print()
print(SEP)
print('  FINAL DELIVERABLES CHECKLIST')
print(SEP)

deliverables = [
    (DEST_NB,  'Adult_Income_Data_Science_Final.ipynb'),
    (DOCX,     'Adult_Income_Data_Science_Report.docx'),
    (CLN_CSV,  'outputs/cleaned_adult.csv'),
    (FE_CSV,   'outputs/featured_adult.csv'),
    (os.path.join(ROOT,'outputs','before_cleaning','13_correlation_heatmap.png'),
                   'before_cleaning charts (sample)'),
    (os.path.join(ROOT,'outputs','after_cleaning','scaling_comparison.png'),
                   'after_cleaning charts (sample)'),
    (os.path.join(ROOT,'outputs','after_feature_engineering','01_age_group.png'),
                   'after_feature_engineering charts (sample)'),
    (os.path.join(ROOT,'outputs','after_transformation','01_log1p_transformation.png'),
                   'after_transformation charts (sample)'),
    (RAW_CSV,  'dataset/adult.csv (original — unchanged)'),
]
all_ok = True
for path, label in deliverables:
    ok = os.path.exists(path)
    if not ok: all_ok = False
    print(f'  {"✅" if ok else "❌"}  {label}')

print()
print(f'  All deliverables present: {"✅ YES" if all_ok else "❌ NO — see above"}')
print()
print(SEP)
print('  FINAL QA COMPLETE')
print(SEP)
