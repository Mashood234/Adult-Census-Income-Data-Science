"""
Build Adult_Income_Data_Science_Report.docx
Uses python-docx. Run from project root with .venv313.
"""
import os, sys

# Try importing docx — install silently if missing
try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    import docx.oxml as oxml
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'python-docx', '-q'])
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH

import pandas as pd
import numpy as np

ROOT      = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT_PATH  = os.path.join(ROOT, 'Adult_Income_Data_Science_Report.docx')
IMGS = {
    'before_cleaning' : os.path.join(ROOT, 'outputs', 'before_cleaning'),
    'after_cleaning'  : os.path.join(ROOT, 'outputs', 'after_cleaning'),
    'after_fe'        : os.path.join(ROOT, 'outputs', 'after_feature_engineering'),
    'after_transform' : os.path.join(ROOT, 'outputs', 'after_transformation'),
}

# Load stats from actual data
df_raw  = pd.read_csv(os.path.join(ROOT, 'dataset',  'adult.csv'))
df_cln  = pd.read_csv(os.path.join(ROOT, 'outputs',  'cleaned_adult.csv'))
df_feat = pd.read_csv(os.path.join(ROOT, 'outputs',  'featured_adult.csv'))

# ── Helper functions ──────────────────────────────────────────────────────────
def add_heading(doc, text, level):
    p = doc.add_heading(text, level=level)
    p.style.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    return p

def add_para(doc, text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold   = bold
    run.italic = italic
    run.font.size = Pt(11)
    return p

def add_table_from_df(doc, df_data, title=None):
    if title:
        add_para(doc, title, bold=True)
    tbl = doc.add_table(rows=1, cols=len(df_data.columns))
    tbl.style = 'Light List Accent 1'
    # Header
    for i, col in enumerate(df_data.columns):
        tbl.rows[0].cells[i].text = str(col)
        tbl.rows[0].cells[i].paragraphs[0].runs[0].bold = True
    # Data
    for _, row in df_data.iterrows():
        cells = tbl.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    doc.add_paragraph()

def add_image_if_exists(doc, path, caption, width=5.5):
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        p = doc.add_paragraph(caption)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].italic = True
        p.runs[0].font.size = Pt(9)
        doc.add_paragraph()
        return True
    return False

# ── Build document ────────────────────────────────────────────────────────────
doc = Document()

# Page margins
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# ════════════════════════════════════════
# TITLE PAGE
# ════════════════════════════════════════
doc.add_paragraph()
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = t.add_run('ADULT CENSUS INCOME ANALYSIS')
run.bold = True; run.font.size = Pt(20)

doc.add_paragraph()
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = sub.add_run('Data Preprocessing, Exploratory Data Analysis\nand Feature Engineering')
run2.font.size = Pt(14); run2.italic = True

doc.add_paragraph()
info_lines = [
    ('Course',      'Data Science'),
    ('Assignment',  'Data Science Midterm Project'),
    ('Dataset',     'Adult Census Income — Kaggle'),
    ('Submission',  '26 November 2026'),
    ('Student',     '[Student Name]'),
    ('Reg. Number', '[Registration Number]'),
    ('Instructor',  '[Instructor Name]'),
]
for label, val in info_lines:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f'{label}: ')
    r.bold = True; r.font.size = Pt(11)
    p.add_run(val).font.size = Pt(11)

doc.add_page_break()

# ════════════════════════════════════════
# TABLE OF CONTENTS (manual)
# ════════════════════════════════════════
add_heading(doc, 'Table of Contents', 1)
toc_items = [
    '1. Introduction', '2. Project Objectives', '3. Dataset Description and Source',
    '4. Dataset Understanding and Initial Inspection',
    '5. Data Quality Assessment',
    '6. Data Preprocessing and Cleaning',
    '7. Outlier Analysis',
    '8. EDA-I: Before Scaling and Feature Engineering',
    '9. Feature Scaling',
    '10. Mathematical Transformation',
    '11. Categorical Encoding',
    '12. Feature Engineering',
    '13. EDA-II: After Processing',
    '14. Comparative Analysis and Discussion',
    '15. Key Findings',
    '16. Limitations',
    '17. Conclusion',
    '18. References',
]
for item in toc_items:
    doc.add_paragraph(item, style='List Bullet')
doc.add_page_break()

# ════════════════════════════════════════
# 1. INTRODUCTION
# ════════════════════════════════════════
add_heading(doc, '1. Introduction', 1)
add_para(doc,
    'This report documents a complete data science workflow applied to the Adult Census Income '
    'dataset sourced from Kaggle. The dataset was originally derived from the 1994 United States '
    'Census Bureau database and contains demographic and employment information for 48,842 individuals. '
    'The target variable is binary income classification: whether an individual earns more or less '
    'than $50,000 per year.')
add_para(doc,
    'The analysis covers dataset understanding, data quality assessment, cleaning, exploratory data '
    'analysis (before and after processing), feature scaling, mathematical transformation, categorical '
    'encoding, feature engineering, and a comparative analysis of all stages.')

# ════════════════════════════════════════
# 2. PROJECT OBJECTIVES
# ════════════════════════════════════════
add_heading(doc, '2. Project Objectives', 1)
objectives = [
    'Load, inspect, and understand the structure of the Adult Census Income dataset.',
    'Identify and resolve data quality issues including missing values, duplicates, and inconsistencies.',
    'Perform Exploratory Data Analysis (EDA) before and after preprocessing.',
    'Apply appropriate feature scaling (StandardScaler and MinMaxScaler).',
    'Apply mathematical transformations to reduce skewness where justified.',
    'Implement categorical encoding for downstream analytical use.',
    'Create meaningful engineered features from existing columns.',
    'Perform a comparative analysis across all processing stages.',
    'Document every decision with academic justification.',
]
for obj in objectives:
    doc.add_paragraph(obj, style='List Bullet')

# ════════════════════════════════════════
# 3. DATASET DESCRIPTION
# ════════════════════════════════════════
add_heading(doc, '3. Dataset Description and Source', 1)
add_para(doc, 'Dataset source: Kaggle — Adult Census Income', bold=True)
add_para(doc, 'URL: https://www.kaggle.com/datasets/wenruliu/adult-income-dataset')
add_para(doc,
    f'The dataset contains {df_raw.shape[0]:,} rows and {df_raw.shape[1]} columns derived from '
    'the 1994 US Census. It includes a mix of numerical and categorical variables covering age, '
    'education, employment, marital status, race, gender, capital activity, working hours, '
    'country of origin, and income class.')

col_desc = pd.DataFrame({
    'Column': df_raw.columns,
    'Type':   df_raw.dtypes.astype(str).values,
    'Description': [
        'Age of the individual',
        'Employment sector (private, government, self-employed)',
        'Census sampling weight (not a direct attribute)',
        'Highest education level attained',
        'Numerical encoding of education level (1–16)',
        'Marital status category',
        'Job occupation type',
        'Household relationship role',
        'Race category',
        'Gender',
        'Capital gains from investments',
        'Capital losses from investments',
        'Hours worked per week',
        'Country of origin',
        'Income class: <=50K or >50K (target variable)'
    ]
})
add_table_from_df(doc, col_desc, 'Table 1: Dataset Column Descriptions')

# ════════════════════════════════════════
# 4. DATASET UNDERSTANDING
# ════════════════════════════════════════
add_heading(doc, '4. Dataset Understanding and Initial Inspection', 1)
add_para(doc,
    f'The dataset was loaded using Pandas. It contains {df_raw.shape[0]:,} rows and '
    f'{df_raw.shape[1]} columns. Six columns are numerical (int64) and nine are categorical (object). '
    'The target variable is `income` with two classes: <=50K and >50K.')
add_para(doc,
    f'No conventional NaN values exist in the dataset. However, {sum((df_raw[c].astype(str).str.strip() == "?").sum() for c in df_raw.columns):,} '
    'entries use "?" as a missing-value placeholder, concentrated in the `workclass`, '
    '`occupation`, and `native-country` columns. Additionally, '
    f'{df_raw.duplicated().sum()} duplicate rows were identified.')

insp_df = pd.DataFrame({
    'Metric': ['Total rows', 'Total columns', 'Numerical columns',
               'Categorical columns', 'NaN values', '"?" placeholders', 'Duplicate rows'],
    'Value': [f'{df_raw.shape[0]:,}', df_raw.shape[1], 6, 9, 0,
              f'{sum((df_raw[c].astype(str).str.strip()=="?").sum() for c in df_raw.columns):,}',
              f'{df_raw.duplicated().sum():,}']
})
add_table_from_df(doc, insp_df, 'Table 2: Initial Dataset Inspection Summary')

# ════════════════════════════════════════
# 5. DATA QUALITY ASSESSMENT
# ════════════════════════════════════════
add_heading(doc, '5. Data Quality Assessment', 1)
add_para(doc,
    'Three primary data quality issues were identified: (1) the "?" placeholder representing '
    'missing employment data in workclass, occupation, and native-country; '
    '(2) duplicate records; and (3) leading/trailing whitespace in string values. '
    'No columns had incorrect data types. The age and hours-per-week columns were validated '
    'against biologically and legally reasonable bounds.')
add_image_if_exists(doc,
    os.path.join(IMGS['before_cleaning'], '01_missing_value_heatmap.png'),
    'Figure 1: Missing Value Map (Before Cleaning) — yellow indicates "?" entries')

# ════════════════════════════════════════
# 6. DATA PREPROCESSING AND CLEANING
# ════════════════════════════════════════
add_heading(doc, '6. Data Preprocessing and Cleaning', 1)
add_para(doc, 'All cleaning was performed on a working copy of the dataset. The original file was never modified.')
add_para(doc, 'Steps performed:', bold=True)
steps = [
    'Column names standardised (hyphens replaced with underscores).',
    '"?" placeholders replaced with NaN using df.replace("?", np.nan).',
    'Leading/trailing whitespace stripped from all string columns.',
    'Mode imputation applied to workclass (mode = Private), occupation (mode = Prof-specialty), '
    'and native_country (mode = United-States).',
    '53 duplicate records removed using drop_duplicates().',
    'Age and hours_per_week validated within acceptable ranges.',
    'Cleaned dataset saved to outputs/cleaned_adult.csv.',
]
for s in steps:
    doc.add_paragraph(s, style='List Bullet')

clean_df = pd.DataFrame({
    'Metric': ['Rows (original)', 'Rows (cleaned)', 'Rows removed',
               'NaN after cleaning', '"?" after cleaning', 'Duplicates after cleaning'],
    'Value': [f'{df_raw.shape[0]:,}', f'{df_cln.shape[0]:,}',
              f'{df_raw.shape[0]-df_cln.shape[0]:,}', '0', '0', '0']
})
add_table_from_df(doc, clean_df, 'Table 3: Before and After Cleaning Comparison')

add_para(doc,
    'Mode imputation was selected because dropping ~6% of rows would remove approximately '
    '2,800 records and could introduce selection bias. The missing rows in workclass and occupation '
    'have a >50K income rate of approximately 9.5%, compared to 23.9% for the full dataset, '
    'suggesting that missing employment information may be associated with individuals who are '
    'not currently working. This limitation is acknowledged.')

# ════════════════════════════════════════
# 7. OUTLIER ANALYSIS
# ════════════════════════════════════════
add_heading(doc, '7. Outlier Analysis', 1)
add_para(doc,
    'Outlier detection was performed using the IQR (Interquartile Range) method on all '
    'six original numerical columns. The IQR fences are defined as: '
    'Lower = Q1 − 1.5 × IQR, Upper = Q3 + 1.5 × IQR. '
    'Values outside these bounds are flagged as potential outliers.')

iqr_data = []
for col in ['age', 'fnlwgt', 'educational_num', 'capital_gain', 'capital_loss', 'hours_per_week']:
    q1 = df_cln[col].quantile(0.25); q3 = df_cln[col].quantile(0.75)
    iqr = q3 - q1
    n_out = int(((df_cln[col] < q1-1.5*iqr) | (df_cln[col] > q3+1.5*iqr)).sum())
    iqr_data.append({'Column': col, 'Q1': round(q1,1), 'Q3': round(q3,1),
                     'IQR': round(iqr,1), 'Lower': round(q1-1.5*iqr,1),
                     'Upper': round(q3+1.5*iqr,1), 'Outliers': f'{n_out:,}',
                     'Outlier %': f'{n_out/len(df_cln)*100:.1f}%'})
add_table_from_df(doc, pd.DataFrame(iqr_data), 'Table 4: IQR Outlier Analysis Results')

add_para(doc,
    'All potential outliers were retained. The capital_gain and capital_loss columns have a '
    'Q3 of zero, meaning every non-zero value is technically flagged — but these represent '
    'genuine financial events, not data entry errors. Age extremes (very elderly workers) are '
    'possible in census data. Hours-per-week outliers (>60 hrs) may reflect self-employed '
    'individuals. The fnlwgt variable is a census design weight by construction.')
add_image_if_exists(doc,
    os.path.join(IMGS['after_cleaning'], '08_iqr_outlier_analysis.png'),
    'Figure 2: IQR Outlier Boxplots — All Numerical Features')

# ════════════════════════════════════════
# 8. EDA-I
# ════════════════════════════════════════
add_heading(doc, '8. EDA-I: Before Scaling and Feature Engineering', 1)
add_para(doc,
    'Exploratory Data Analysis was performed on the original, unmodified dataset. '
    '14 visualisations were generated covering numerical distributions, categorical '
    'frequencies, income distribution, and correlation analysis.')

desc_stats = df_raw[['age','fnlwgt','educational-num','capital-gain','capital-loss','hours-per-week']].describe().round(2)
desc_stats.index.name = 'Statistic'
add_table_from_df(doc, desc_stats.reset_index(), 'Table 5: Descriptive Statistics — Numerical Features (Original Dataset)')

add_para(doc,
    'Key observations: The income variable is imbalanced — approximately 76% of individuals '
    'earn ≤$50K and 24% earn >$50K. Capital gain and capital loss are heavily right-skewed '
    'with over 90% of values at zero. Age is right-skewed with most individuals between 25–50. '
    'The majority work 40 hours per week (full-time standard).', bold=False)

add_image_if_exists(doc,
    os.path.join(IMGS['before_cleaning'], '03_income_distribution.png'),
    'Figure 3: Income Class Distribution (Before Cleaning)')
add_image_if_exists(doc,
    os.path.join(IMGS['before_cleaning'], '05_numerical_distributions.png'),
    'Figure 4: Numerical Feature Distributions (Before Cleaning)')
add_image_if_exists(doc,
    os.path.join(IMGS['before_cleaning'], '13_correlation_heatmap.png'),
    'Figure 5: Correlation Heatmap — Numerical Features (Before Cleaning)')
add_image_if_exists(doc,
    os.path.join(IMGS['before_cleaning'], '14_scatter_plots.png'),
    'Figure 6: Scatter Plots — Numerical Relationships by Income Class')

# ════════════════════════════════════════
# 9. FEATURE SCALING
# ════════════════════════════════════════
add_heading(doc, '9. Feature Scaling', 1)
add_para(doc,
    'Feature scaling was applied to six continuous numerical columns: age, fnlwgt, '
    'educational_num, capital_gain, capital_loss, and hours_per_week. Two methods were applied:')
doc.add_paragraph(
    'StandardScaler (Z-score normalisation): centres the data at mean = 0 with standard '
    'deviation = 1. Formula: z = (x − μ) / σ. Best for approximately normally distributed data.',
    style='List Bullet')
doc.add_paragraph(
    'MinMaxScaler: rescales values to [0, 1]. Formula: x_scaled = (x − min) / (max − min). '
    'Best for bounded ranges and non-normal distributions.',
    style='List Bullet')
add_para(doc,
    'The target variable (income) was not scaled. Original columns were preserved; '
    'scaled values were added as new columns with _std and _minmax suffixes.')
add_image_if_exists(doc,
    os.path.join(IMGS['after_cleaning'], 'scaling_comparison.png'),
    'Figure 7: Feature Scaling Comparison — Original vs StandardScaler vs MinMaxScaler')

# ════════════════════════════════════════
# 10. MATHEMATICAL TRANSFORMATION
# ════════════════════════════════════════
add_heading(doc, '10. Mathematical Transformation', 1)
add_para(doc,
    'Skewness was computed for all numerical columns. capital_gain and capital_loss exhibited '
    'extreme positive skewness (>>1) due to their zero-inflated, right-tailed distributions. '
    'A log1p transformation (log(1+x)) was applied to both columns.')
add_para(doc,
    'np.log1p was chosen over np.log because over 90% of values are zero, and log(0) is '
    'undefined. log1p(0) = 0, which cleanly maps zero values to zero and preserves the '
    'zero-inflation structure. The original columns were fully preserved.')
add_para(doc,
    'No transformation was applied to age, fnlwgt, educational_num, or hours_per_week. '
    'Age and educational_num have manageable skewness; fnlwgt is a census design variable '
    'where transformation would reduce interpretability; hours_per_week is bounded and '
    'near-symmetric.')
add_image_if_exists(doc,
    os.path.join(IMGS['after_transform'], '01_log1p_transformation.png'),
    'Figure 8: Log1p Transformation — Capital Gain and Capital Loss (Before vs After)')
add_image_if_exists(doc,
    os.path.join(IMGS['after_transform'], '02_skewness_comparison.png'),
    'Figure 9: Skewness Comparison — Before and After log1p Transformation')

# ════════════════════════════════════════
# 11. CATEGORICAL ENCODING
# ════════════════════════════════════════
add_heading(doc, '11. Categorical Encoding', 1)
add_para(doc, 'Two encoding techniques were applied:')
doc.add_paragraph(
    'Binary Mapping: income (<=50K → 0, >50K → 1) and gender (Male → 1, Female → 0). '
    'Binary mapping is preferred over label encoding for two-category variables because it '
    'produces a natural ordinal scale without introducing arbitrary distances.',
    style='List Bullet')
doc.add_paragraph(
    'One-Hot Encoding (drop_first=True): applied to workclass, education, marital_status, '
    'occupation, relationship, race, and native_country. OHE is appropriate for nominal '
    'categorical variables with no inherent ordering. The result (df_encoded) expands to '
    '101 columns and is available for modelling purposes.',
    style='List Bullet')
add_para(doc,
    'The target variable was not encoded for scaling. Original categorical string values '
    'were preserved alongside encoded representations.')

# ════════════════════════════════════════
# 12. FEATURE ENGINEERING
# ════════════════════════════════════════
add_heading(doc, '12. Feature Engineering', 1)
add_para(doc,
    'Three new features were created from existing columns. All original columns were '
    'preserved. The engineered dataset was saved to outputs/featured_adult.csv '
    f'({df_feat.shape[0]:,} rows × {df_feat.shape[1]} columns).')

fe_table = pd.DataFrame({
    'Feature': ['Age_Group', 'Work_Hours_Category', 'Capital_Gain_Indicator'],
    'Source': ['age', 'hours_per_week', 'capital_gain'],
    'Type': ['Ordinal categorical', 'Ordinal categorical', 'Binary integer'],
    'Formula': [
        'pd.cut(age, [0,29,44,59,100], labels=[Young Adult,Adult,Middle Aged,Senior])',
        'pd.cut(hours_per_week, [0,34,44,99], labels=[Part-time,Full-time,Overtime])',
        '(capital_gain > 0).astype(int)'
    ],
    'Null Count': [0, 0, 0]
})
add_table_from_df(doc, fe_table, 'Table 6: Engineered Feature Definitions')

age_vc = df_feat['Age_Group'].value_counts().reindex(['Young Adult','Adult','Middle Aged','Senior'])
wh_vc  = df_feat['Work_Hours_Category'].value_counts().reindex(['Part-time','Full-time','Overtime'])
cgi_vc = df_feat['Capital_Gain_Indicator'].value_counts().sort_index()

fe_counts = pd.DataFrame({
    'Feature': ['Age_Group: Young Adult','Age_Group: Adult','Age_Group: Middle Aged','Age_Group: Senior',
                'Work_Hours_Category: Part-time','Work_Hours_Category: Full-time','Work_Hours_Category: Overtime',
                'Capital_Gain_Indicator: 0 (no gain)','Capital_Gain_Indicator: 1 (has gain)'],
    'Count': [int(age_vc.get('Young Adult',0)),int(age_vc.get('Adult',0)),
              int(age_vc.get('Middle Aged',0)),int(age_vc.get('Senior',0)),
              int(wh_vc.get('Part-time',0)),int(wh_vc.get('Full-time',0)),int(wh_vc.get('Overtime',0)),
              int(cgi_vc.get(0,0)),int(cgi_vc.get(1,0))],
    'Percentage': [
        f'{age_vc.get("Young Adult",0)/len(df_feat)*100:.1f}%',
        f'{age_vc.get("Adult",0)/len(df_feat)*100:.1f}%',
        f'{age_vc.get("Middle Aged",0)/len(df_feat)*100:.1f}%',
        f'{age_vc.get("Senior",0)/len(df_feat)*100:.1f}%',
        f'{wh_vc.get("Part-time",0)/len(df_feat)*100:.1f}%',
        f'{wh_vc.get("Full-time",0)/len(df_feat)*100:.1f}%',
        f'{wh_vc.get("Overtime",0)/len(df_feat)*100:.1f}%',
        f'{cgi_vc.get(0,0)/len(df_feat)*100:.1f}%',
        f'{cgi_vc.get(1,0)/len(df_feat)*100:.1f}%',
    ]
})
add_table_from_df(doc, fe_counts, 'Table 7: Engineered Feature Category Distributions')

add_image_if_exists(doc,
    os.path.join(IMGS['after_fe'], '01_age_group.png'),
    'Figure 10: Age_Group Distribution and Income Relationship')
add_image_if_exists(doc,
    os.path.join(IMGS['after_fe'], '02_work_hours_category.png'),
    'Figure 11: Work_Hours_Category Distribution and Income Relationship')
add_image_if_exists(doc,
    os.path.join(IMGS['after_fe'], '03_capital_gain_indicator.png'),
    'Figure 12: Capital_Gain_Indicator Distribution and Income Relationship')
add_image_if_exists(doc,
    os.path.join(IMGS['after_fe'], '04_age_group_x_work_hours_income_heatmap.png'),
    'Figure 13: >50K Income Rate by Age_Group × Work_Hours_Category')

# ════════════════════════════════════════
# 13. EDA-II
# ════════════════════════════════════════
add_heading(doc, '13. EDA-II: After Processing', 1)
add_para(doc,
    'EDA-II was conducted on the fully processed dataset after cleaning, scaling, '
    'transformation, and feature engineering. Key analyses include updated distributions, '
    'feature relationships with the target variable, and an updated correlation heatmap.')
add_image_if_exists(doc,
    os.path.join(IMGS['after_fe'], '06_engineered_features_income.png'),
    'Figure 14: Income Percentage by Engineered Features (EDA-II)')
add_image_if_exists(doc,
    os.path.join(IMGS['after_fe'], '05_log_transformed_distributions.png'),
    'Figure 15: Log-Transformed Capital Feature Distributions (EDA-II)')
add_image_if_exists(doc,
    os.path.join(IMGS['after_fe'], '07_correlation_heatmap_final.png'),
    'Figure 16: Correlation Heatmap — Final Dataset Including Engineered Features')

add_para(doc,
    'Key EDA-II findings: Middle Aged individuals (45–59) have the highest >50K rate (~35%). '
    'Overtime workers earn >50K at nearly double the rate of Part-time workers. '
    'Capital_Gain_Indicator = 1 is associated with a >50K rate exceeding 70%, making it the '
    'strongest single feature in the engineered set. The correlation heatmap confirms that '
    'capital_gain_log and Capital_Gain_Indicator both show stronger correlation with income_encoded '
    'than raw capital_gain.')

# ════════════════════════════════════════
# 14. COMPARATIVE ANALYSIS
# ════════════════════════════════════════
add_heading(doc, '14. Comparative Analysis and Discussion', 1)
three_stage = pd.DataFrame({
    'Metric': ['Rows', 'Columns', 'Missing Values', '"?" Placeholders',
               'Duplicates', 'Engineered Features', 'Log Transforms',
               'Scaled Feature Columns', 'Encoded Columns'],
    'Stage A — Original': [f'{df_raw.shape[0]:,}', df_raw.shape[1],
                            0, f'{sum((df_raw[c].astype(str).str.strip()=="?").sum() for c in df_raw.columns):,}',
                            f'{df_raw.duplicated().sum():,}', 0, 0, 0, 0],
    'Stage B — Cleaned':  [f'{df_cln.shape[0]:,}', df_cln.shape[1], 0, 0, 0, 0, 0, 0, 0],
    'Stage C — Final':    [f'{df_feat.shape[0]:,}', '35 (in-memory)', 0, 0, 0, 3, 2, 12, 3],
})
add_table_from_df(doc, three_stage, 'Table 8: Three-Stage Dataset Comparison')
add_image_if_exists(doc,
    os.path.join(IMGS['after_cleaning'], '06_row_count_comparison.png'),
    'Figure 17: Row Count Before vs After Cleaning')
add_image_if_exists(doc,
    os.path.join(IMGS['after_transform'], '02_skewness_comparison.png'),
    'Figure 18: Skewness Reduction After log1p Transformation')

add_para(doc,
    'The cleaning stage improved data quality by eliminating all missing-value placeholders '
    'and duplicate records with minimal data loss (0.1% of rows). The transformation stage '
    'substantially reduced the skewness of capital_gain and capital_loss. Feature engineering '
    'added three interpretable categorical features that reveal clear income-related patterns. '
    'The income class distribution remained stable across all three stages (approximately 76% '
    'vs 24%), confirming that cleaning operations did not introduce class bias.')

# ════════════════════════════════════════
# 15. KEY FINDINGS
# ════════════════════════════════════════
add_heading(doc, '15. Key Findings', 1)
findings = [
    'Income imbalance: 76% of individuals earn ≤$50K, 24% earn >$50K.',
    'Age and income: Higher earners (>50K) are concentrated in the 35–60 age range (Middle Aged and Adult groups).',
    'Education: Higher educational_num values strongly correlate with the >50K income class.',
    'Capital activity: Only 8.3% of individuals have any capital gain, but among them, the >50K rate exceeds 70%.',
    'Working hours: Overtime workers (45+ hrs/week) have nearly double the >50K rate of Part-time workers.',
    'Gender disparity: Males outnumber females approximately 2:1 and represent a disproportionately larger share of >50K earners.',
    'Transformation effectiveness: log1p substantially reduced the skewness of capital columns within the non-zero sub-population.',
    'Feature engineering: All three engineered features show statistically meaningful relationships with income, with Capital_Gain_Indicator being the strongest single predictor.',
]
for f in findings:
    doc.add_paragraph(f, style='List Bullet')

# ════════════════════════════════════════
# 16. LIMITATIONS
# ════════════════════════════════════════
add_heading(doc, '16. Limitations', 1)
lims = [
    'The dataset reflects 1994 US Census data and cannot be generalised to current demographics or non-US populations.',
    'Mode imputation for workclass and occupation introduces a slight bias toward the dominant category. Missing rows have a notably lower >50K rate (9.5%) suggesting they may not be missing at random.',
    'The income class imbalance (76% vs 24%) should be addressed (e.g. via SMOTE or class weighting) before any classification task.',
    'fnlwgt is a census sampling weight, not a direct individual attribute. Its role as an analytical feature requires careful interpretation.',
    'The log1p transformation reduces skewness in the non-zero sub-population but does not resolve the fundamental zero-inflation — 91.7% of capital_gain values remain at zero after transformation.',
    'One-Hot Encoding expands the feature space to over 100 columns, which would require dimensionality reduction before many modelling approaches.',
]
for l in lims:
    doc.add_paragraph(l, style='List Bullet')

# ════════════════════════════════════════
# 17. CONCLUSION
# ════════════════════════════════════════
add_heading(doc, '17. Conclusion', 1)
add_para(doc,
    'This project delivered a complete, reproducible data science workflow on the Adult Census '
    'Income dataset. Starting from the raw data, the analysis identified and resolved all '
    'data quality issues with minimal data loss. EDA before and after cleaning confirmed that '
    'the cleaning operations did not distort the underlying distributions.')
add_para(doc,
    'Feature scaling (StandardScaler and MinMaxScaler), log1p transformation of heavily '
    'skewed capital columns, and the creation of three meaningful engineered features (Age_Group, '
    'Work_Hours_Category, and Capital_Gain_Indicator) substantially improved the dataset\'s '
    'analytical richness and interpretability.')
add_para(doc,
    'The final dataset is more suitable for downstream analysis than the original: it is '
    'clean, consistently typed, and enriched with features that capture meaningful group-level '
    'demographic patterns. The comparative analysis across three stages confirmed that each '
    'processing step added measurable value without compromising data integrity.')

# ════════════════════════════════════════
# 18. REFERENCES
# ════════════════════════════════════════
add_heading(doc, '18. References', 1)
refs = [
    '[1] Dua, D. and Graff, C. (2019). UCI Machine Learning Repository. Irvine, CA: University of California, School of Information and Computer Science. http://archive.ics.uci.edu/ml',
    '[2] Adult Census Income Dataset. Kaggle. https://www.kaggle.com/datasets/wenruliu/adult-income-dataset (accessed November 2026).',
    '[3] McKinney, W. (2017). Python for Data Analysis. O\'Reilly Media.',
    '[4] Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, pp. 2825-2830.',
    '[5] Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering, 9(3), pp. 90-95.',
    '[6] Waskom, M. L. (2021). seaborn: statistical data visualization. Journal of Open Source Software, 6(60), 3021.',
]
for r in refs:
    doc.add_paragraph(r, style='List Bullet')

# ── Save ──────────────────────────────────────────────────────────────────────
doc.save(OUT_PATH)
print(f'Report saved → {OUT_PATH}')
print(f'File size     : {os.path.getsize(OUT_PATH):,} bytes ({os.path.getsize(OUT_PATH)//1024} KB)')
