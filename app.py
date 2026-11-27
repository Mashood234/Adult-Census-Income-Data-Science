"""
app.py — Adult Census Income Analytics Dashboard
9-page Streamlit dashboard for the Adult Census Income Data Science assignment.

Run:
    .venv313/Scripts/python.exe -m streamlit run app.py

All data is loaded read-only from the existing project outputs.
No existing file is modified.
"""

from __future__ import annotations
import os
import warnings
# Suppress Streamlit deprecation notices for use_container_width
# (still functional in 1.67.0 — will be updated when API stabilises)
warnings.filterwarnings("ignore", message=".*use_container_width.*")
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ── Import utils ──────────────────────────────────────────────────────────────
from dashboard_utils import (
    load_raw, load_cleaned, load_featured,
    kpi_html, section, info, warn, success, page_header,
    apply_theme, count_question_marks, iqr_summary,
    chart_income_dist, chart_histogram, chart_box, chart_corr,
    chart_feature_income_pct, skewness_table, csv_download_button,
    PROJECT_ROOT, DIR_BEFORE, DIR_AFTER, DIR_FE, DIR_TRANS,
    NAVY, BLUE, INCOME_COLORS,
)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Adult Census Income Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject CSS ────────────────────────────────────────────────────────────────
css_file = PROJECT_ROOT / "assets" / "style.css"
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text()}</style>", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
df_raw = load_raw()
df_cln = load_cleaned()
df_fe  = load_featured()

# Numerical columns (using cleaned underscore names)
NUM_COLS = ["age", "fnlwgt", "educational_num",
            "capital_gain", "capital_loss", "hours_per_week"]
# Same in raw (hyphenated)
NUM_COLS_RAW = ["age", "fnlwgt", "educational-num",
                "capital-gain", "capital-loss", "hours-per-week"]

# ── Sidebar navigation ────────────────────────────────────────────────────────
st.sidebar.markdown(
    """
    <div style="text-align:center;padding:16px 0 8px 0;">
      <div style="font-size:2rem;">📊</div>
      <div style="font-size:1.05rem;font-weight:700;color:#fff;
                  letter-spacing:0.3px;">Adult Census Income</div>
      <div style="font-size:0.75rem;color:#94a3b8;margin-top:2px;">
        Analytics Dashboard</div>
    </div>
    <hr style="border-color:#334d6e;margin:8px 0 16px 0;">
    """,
    unsafe_allow_html=True,
)

PAGES = [
    "🏠  Overview",
    "🔍  Dataset Explorer",
    "🧹  Data Cleaning",
    "📈  Exploratory Data Analysis",
    "📦  Outlier Analysis",
    "🔧  Feature Engineering",
    "⚖️  Transformations & Scaling",
    "📊  Comparative Analysis",
    "ℹ️  About Project",
]

page = st.sidebar.radio("Navigate", PAGES, label_visibility="collapsed")

st.sidebar.markdown(
    """
    <hr style="border-color:#334d6e;margin:16px 0 10px 0;">
    <div style="font-size:0.72rem;color:#64748b;text-align:center;">
      Academic Data Science Project<br>
      Dataset: Kaggle — Adult Census Income<br>
      Python 3.13 · Streamlit 1.67
    </div>
    """,
    unsafe_allow_html=True,
)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
if page == PAGES[0]:
    page_header(
        "Adult Census Income Analytics",
        "Data Preprocessing · Exploratory Data Analysis · Feature Engineering"
    )

    # KPI cards — all computed from actual CSVs
    q_marks  = int(count_question_marks(df_raw).sum())
    dups_raw = int(df_raw.duplicated().sum())   # pre-normalisation
    removed  = df_raw.shape[0] - df_cln.shape[0]
    eng_feats = sum(1 for c in ["Age_Group","Work_Hours_Category","Capital_Gain_Indicator"]
                    if c in df_fe.columns)

    kpi_data = [
        ("📋", f"{df_raw.shape[0]:,}", "Original Records"),
        ("✅", f"{df_cln.shape[0]:,}", "Cleaned Records"),
        ("📐", str(df_raw.shape[1]),  "Original Features"),
        ("🔧", str(eng_feats),        "Engineered Features"),
        ("🗑️",  f"{removed:,}",       "Duplicates Removed"),
        ("❓", f"{q_marks:,}",        "Missing Placeholders"),
    ]

    # Row 1 — first 3 KPI cards
    row1 = st.columns(3, gap="medium")
    for col_ui, (icon, val, lbl) in zip(row1, kpi_data[:3]):
        col_ui.markdown(kpi_html(icon, val, lbl), unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # Row 2 — last 3 KPI cards
    row2 = st.columns(3, gap="medium")
    for col_ui, (icon, val, lbl) in zip(row2, kpi_data[3:]):
        col_ui.markdown(kpi_html(icon, val, lbl), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Processing pipeline
    section("Dataset Processing Pipeline")
    c1, c2, c3 = st.columns(3)
    for col_ui, stage, details, badge_cls in [
        (c1, "Stage A — Original",
         f"{df_raw.shape[0]:,} rows · {df_raw.shape[1]} cols · {q_marks:,} '?' entries",
         "badge-blue"),
        (c2, "Stage B — Cleaned",
         f"{df_cln.shape[0]:,} rows · {df_cln.shape[1]} cols · 0 missing",
         "badge-green"),
        (c3, "Stage C — Feature Engineered",
         f"{df_fe.shape[0]:,} rows · {df_fe.shape[1]} cols · 3 new features",
         "badge-orange"),
    ]:
        col_ui.markdown(
            f"""<div class="kpi-card">
                  <span class="badge {badge_cls}">{stage}</span>
                  <div style="font-size:0.85rem;color:#475569;margin-top:8px;">{details}</div>
                </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Income distribution + row count comparison side by side
    col_a, col_b = st.columns(2)
    with col_a:
        section("Income Class Distribution")
        fig = chart_income_dist(df_raw, "Income Distribution (Original Dataset)")
        st.plotly_chart(fig, use_container_width=True)
        pct_low = df_raw["income"].value_counts(normalize=True).get("<=50K", 0) * 100
        st.caption(f"≈{pct_low:.1f}% earn ≤$50K · class imbalance present throughout all stages")

    with col_b:
        section("Original vs Cleaned Record Count")
        fig2 = go.Figure(go.Bar(
            x=["Original", "Cleaned", "Featured"],
            y=[df_raw.shape[0], df_cln.shape[0], df_fe.shape[0]],
            marker_color=[NAVY, BLUE, "#3b82f6"],
            text=[f"{n:,}" for n in [df_raw.shape[0], df_cln.shape[0], df_fe.shape[0]]],
            textposition="outside",
        ))
        fig2.update_layout(
            title="Row Counts Across Processing Stages",
            yaxis=dict(range=[0, df_raw.shape[0] * 1.12]),
        )
        apply_theme(fig2)
        st.plotly_chart(fig2, use_container_width=True)
        st.caption(f"{removed:,} duplicate rows removed during cleaning (0.1% of original)")

    # Project objectives
    section("Project Objectives")
    objectives = [
        "Load and inspect the Adult Census Income dataset.",
        "Identify and resolve data quality issues: '?' placeholders, duplicates, whitespace.",
        "Perform Exploratory Data Analysis (EDA) before and after preprocessing.",
        "Apply feature scaling (StandardScaler and MinMaxScaler) to continuous features.",
        "Apply log1p mathematical transformation to reduce skewness in capital columns.",
        "Engineer three meaningful new features: Age_Group, Work_Hours_Category, Capital_Gain_Indicator.",
        "Conduct a three-stage comparative analysis across original, cleaned, and featured datasets.",
        "Document all decisions and produce a reproducible academic Jupyter Notebook and Word report.",
    ]
    for i, obj in enumerate(objectives, 1):
        st.markdown(f"**{i}.** {obj}")

    info("Dataset source: Kaggle — Adult Census Income  "
         "[https://www.kaggle.com/datasets/wenruliu/adult-income-dataset]"
         "  |  Original data: 1994 US Census Bureau")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — DATASET EXPLORER
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[1]:
    page_header("Dataset Explorer", "Inspect the original, cleaned, and featured datasets")

    dataset_choice = st.selectbox(
        "Select dataset",
        ["Original (dataset/adult.csv)",
         "Cleaned (outputs/cleaned_adult.csv)",
         "Feature-Engineered (outputs/featured_adult.csv)"]
    )

    df_view, csv_name = {
        "Original (dataset/adult.csv)"                        : (df_raw, "adult.csv"),
        "Cleaned (outputs/cleaned_adult.csv)"                 : (df_cln, "cleaned_adult.csv"),
        "Feature-Engineered (outputs/featured_adult.csv)"     : (df_fe,  "featured_adult.csv"),
    }[dataset_choice]

    # Shape summary
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{df_view.shape[0]:,}")
    c2.metric("Columns", df_view.shape[1])
    c3.metric("NaN values", int(df_view.isnull().sum().sum()))
    c4.metric("Duplicate rows", int(df_view.duplicated().sum()))

    # Search / filter
    section("Data Preview")
    search_col = st.selectbox("Filter by column", ["— All —"] + df_view.columns.tolist())
    search_val = ""
    if search_col != "— All —":
        search_val = st.text_input(f"Filter value in '{search_col}'", "")

    df_display = df_view.copy()
    if search_col != "— All —" and search_val:
        mask = df_display[search_col].astype(str).str.contains(search_val, case=False, na=False)
        df_display = df_display[mask]
        st.caption(f"{len(df_display):,} rows match filter")

    st.dataframe(df_display.head(500), use_container_width=True, height=380)
    if len(df_display) > 500:
        st.caption("Showing first 500 matching rows.")

    # Column info
    section("Column Information")
    col_info = pd.DataFrame({
        "Column": df_view.columns,
        "Type":   df_view.dtypes.astype(str).values,
        "Non-Null Count": df_view.notnull().sum().values,
        "Null Count": df_view.isnull().sum().values,
        "Unique Values": [df_view[c].nunique() for c in df_view.columns],
    })
    st.dataframe(col_info, use_container_width=True, hide_index=True)

    # Missing values
    section("Missing Value Summary")
    if dataset_choice.startswith("Original"):
        q_per_col = count_question_marks(df_view)
        q_nonzero = q_per_col[q_per_col > 0].reset_index()
        q_nonzero.columns = ["Column", "? Count"]
        q_nonzero["% of rows"] = (q_nonzero["? Count"] / len(df_view) * 100).round(2)
        st.dataframe(q_nonzero, hide_index=True, use_container_width=True)
        warn(f"The original dataset uses '?' as a missing-value marker — "
             f"{int(q_nonzero['? Count'].sum()):,} entries across "
             f"{len(q_nonzero)} columns.")
    else:
        nan_sum = int(df_view.isnull().sum().sum())
        if nan_sum == 0:
            success("No missing values in this dataset.")
        else:
            mv = df_view.isnull().sum()
            st.dataframe(mv[mv > 0].reset_index().rename(columns={"index":"Column", 0:"NaN Count"}),
                         hide_index=True)

    # Download
    section("Export")
    csv_download_button(df_view, csv_name)
    warn("Download creates a copy for external use. The project source files are never modified.")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — DATA CLEANING
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[2]:
    page_header("Data Cleaning", "Handling missing values, duplicates, and inconsistencies")

    info("The original file `dataset/adult.csv` was **never modified**. All cleaning was "
         "performed on a working copy and saved separately to `outputs/cleaned_adult.csv`.")

    # Before / after stats
    section("Before and After Cleaning")
    q_counts = count_question_marks(df_raw)
    total_q  = int(q_counts.sum())
    removed  = df_raw.shape[0] - df_cln.shape[0]

    cmp = pd.DataFrame({
        "Metric": ["Total Rows", "Total Columns", "NaN Values",
                   "'?' Placeholders", "Duplicate Rows"],
        "Before Cleaning": [f"{df_raw.shape[0]:,}", df_raw.shape[1],
                             int(df_raw.isnull().sum().sum()),
                             f"{total_q:,}", int(df_raw.duplicated().sum())],
        "After Cleaning":  [f"{df_cln.shape[0]:,}", df_cln.shape[1],
                             int(df_cln.isnull().sum().sum()),
                             "0", "0"],
    })
    st.dataframe(cmp, hide_index=True, use_container_width=True)

    success(f"{removed:,} rows removed (duplicates) · {total_q:,} '?' placeholders resolved · 0 NaN remaining")

    # '?' by column
    section("'?' Placeholder Counts by Column (Original Dataset)")
    q_nonzero = q_counts[q_counts > 0].reset_index()
    q_nonzero.columns = ["Column", "Count"]
    q_nonzero["Percentage (%)"] = (q_nonzero["Count"] / len(df_raw) * 100).round(2)

    fig = px.bar(
        q_nonzero, x="Column", y="Count",
        color="Count", color_continuous_scale="Blues",
        text=q_nonzero["Count"].apply(lambda x: f"{x:,}"),
        title="Missing Value Placeholders ('?') by Column",
    )
    fig.update_traces(textposition="outside")
    apply_theme(fig)
    st.plotly_chart(fig, use_container_width=True)

    # Duplicate bar
    section("Duplicate Record Comparison")
    col_a, col_b = st.columns(2)
    with col_a:
        fig2 = go.Figure(go.Bar(
            x=["Before Cleaning", "After Cleaning"],
            y=[int(df_raw.duplicated().sum()), 0],
            marker_color=[NAVY, BLUE],
            text=[str(int(df_raw.duplicated().sum())), "0"],
            textposition="outside",
        ))
        fig2.update_layout(title="Duplicate Rows — Before vs After")
        apply_theme(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    with col_b:
        fig3 = go.Figure(go.Bar(
            x=["Original", "Cleaned"],
            y=[df_raw.shape[0], df_cln.shape[0]],
            marker_color=[NAVY, "#22c55e"],
            text=[f"{df_raw.shape[0]:,}", f"{df_cln.shape[0]:,}"],
            textposition="outside",
        ))
        fig3.update_layout(
            title="Total Row Count — Original vs Cleaned",
            yaxis=dict(range=[0, df_raw.shape[0] * 1.1])
        )
        apply_theme(fig3)
        st.plotly_chart(fig3, use_container_width=True)

    # Cleaning steps
    section("Cleaning Steps Applied")
    steps = [
        ("Column Names", "Hyphens replaced with underscores (`educational-num` → `educational_num`)"),
        ("'?' Placeholders", "Replaced with NaN, then filled using mode imputation"),
        ("Whitespace", "Leading/trailing spaces stripped from all string columns"),
        ("Duplicates", f"{removed:,} exact duplicate rows removed using `drop_duplicates()`"),
        ("Age Range", "Validated: all ages within [15, 100] — no removal needed"),
        ("Hours/Week", "Validated: all values within [1, 99] — no removal needed"),
    ]
    for step, desc in steps:
        st.markdown(f"**{step}:** {desc}")

    # Mode imputation detail
    section("Mode Imputation — Affected Columns")
    for raw_col, clean_col, mode_val, pct in [
        ("workclass",      "workclass",      "Private",       "5.73%"),
        ("occupation",     "occupation",     "Prof-specialty","5.75%"),
        ("native-country", "native_country", "United-States", "1.75%"),
    ]:
        actual_q = int(q_counts.get(raw_col, 0))
        st.markdown(
            f"**`{raw_col}`** — {actual_q:,} missing ({pct})\n\n"
            f"&nbsp;&nbsp;→ Imputed with mode: **`{mode_val}`**"
        )

    warn(
        "The missing rows in `workclass` and `occupation` have a >50K income rate of "
        "approximately 9.5%, compared to 23.9% for the full dataset. This suggests these "
        "individuals may not be currently working. Mode imputation is a pragmatic choice "
        "for this academic project; in a production setting, an 'Unknown' category or "
        "MNAR-aware imputation may be preferable."
    )

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — EXPLORATORY DATA ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[3]:
    page_header("Exploratory Data Analysis", "EDA performed on the original unmodified dataset")

    info("All charts on this page use `dataset/adult.csv` — the original, unmodified data.")

    eda_tab = st.tabs([
        "Income & Age", "Numerical Distributions", "Categorical",
        "Capital Analysis", "Correlation", "Scatter Plots"
    ])

    # ── Tab 1: Income & Age ───────────────────────────────────────────────────
    with eda_tab[0]:
        col_a, col_b = st.columns(2)
        with col_a:
            section("Income Distribution")
            fig = chart_income_dist(df_raw)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("The dataset is imbalanced — ~76% earn ≤$50K and ~24% earn >$50K. "
                       "Any predictive model must account for this imbalance.")

        with col_b:
            section("Age Distribution")
            fig2 = chart_histogram(df_raw, "age", color_col="income",
                                   title="Age Distribution by Income")
            st.plotly_chart(fig2, use_container_width=True)
            st.caption("Higher earners (>$50K) are concentrated in the 35–60 age range, "
                       "consistent with career experience building over time.")

        section("Income Distribution by Gender")
        gender_income = (df_raw.groupby(["gender", "income"])
                         .size().unstack(fill_value=0))
        gender_pct = gender_income.div(gender_income.sum(axis=1), axis=0) * 100
        fig3 = gender_pct.reset_index().melt(
            id_vars="gender", var_name="income", value_name="pct")
        fig3 = px.bar(
            fig3, x="gender", y="pct", color="income",
            barmode="group", color_discrete_map=INCOME_COLORS,
            title="Income % by Gender",
            labels={"pct": "Percentage (%)", "gender": "Gender"},
        )
        apply_theme(fig3)
        st.plotly_chart(fig3, use_container_width=True)
        st.caption("Males outnumber females ~2:1 and represent a disproportionately "
                   "larger share of >$50K earners — a notable gender income disparity.")

    # ── Tab 2: Numerical Distributions ───────────────────────────────────────
    with eda_tab[1]:
        section("Numerical Feature Histograms")
        col_sel = st.selectbox("Choose column", NUM_COLS_RAW, key="hist_col")
        fig = chart_histogram(df_raw, col_sel, title=f"Distribution of {col_sel}")
        st.plotly_chart(fig, use_container_width=True)

        section("Descriptive Statistics")
        st.dataframe(df_raw[NUM_COLS_RAW].describe().round(2), use_container_width=True)

        section("Skewness")
        skew_df = skewness_table(df_raw, NUM_COLS_RAW)
        st.dataframe(skew_df, hide_index=True, use_container_width=True)
        st.caption("`capital-gain` and `capital-loss` show extreme positive skewness "
                   "due to zero-inflation (>90% of values are 0). "
                   "`age` and `hours-per-week` are approximately symmetric.")

        section("Boxplots — All Numerical Features")
        box_data = []
        for col in NUM_COLS_RAW:
            box_data.extend([{"column": col, "value": v} for v in df_raw[col]])
        fig_box = px.box(
            df_raw, y=NUM_COLS_RAW[0],
            title="Select a column below",
            color_discrete_sequence=[BLUE]
        )
        col_box = st.selectbox("Choose column for boxplot", NUM_COLS_RAW, key="box_col")
        fig_box2 = chart_box(df_raw, col_box, title=f"Boxplot: {col_box}")
        st.plotly_chart(fig_box2, use_container_width=True)

    # ── Tab 3: Categorical ────────────────────────────────────────────────────
    with eda_tab[2]:
        cat_cols_raw = df_raw.select_dtypes(include="object").columns.tolist()
        section("Categorical Feature Distribution")
        cat_sel = st.selectbox("Choose column", cat_cols_raw, key="cat_sel")
        vc = df_raw[cat_sel].value_counts().reset_index()
        vc.columns = [cat_sel, "Count"]
        vc["pct"] = (vc["Count"] / len(df_raw) * 100).round(1)
        fig = px.bar(
            vc, y=cat_sel, x="Count",
            orientation="h",
            color="Count", color_continuous_scale="Blues",
            text=vc["pct"].apply(lambda x: f"{x}%"),
            title=f"Distribution of {cat_sel}",
        )
        fig.update_traces(textposition="outside")
        apply_theme(fig, height=max(300, len(vc) * 30))
        st.plotly_chart(fig, use_container_width=True)

        section("Education Distribution")
        edu_vc = df_raw["education"].value_counts().reset_index()
        edu_vc.columns = ["education", "Count"]
        fig2 = px.bar(
            edu_vc, y="education", x="Count",
            orientation="h",
            color="Count", color_continuous_scale="Blues",
            title="Education Level Distribution",
        )
        apply_theme(fig2, height=440)
        st.plotly_chart(fig2, use_container_width=True)
        st.caption("HS-grad and Some-college are the most common levels. "
                   "Advanced degrees (Masters, Doctorate, Prof-school) are strongly "
                   "associated with the >$50K class.")

    # ── Tab 4: Capital Analysis ───────────────────────────────────────────────
    with eda_tab[3]:
        col_a, col_b = st.columns(2)
        with col_a:
            section("Capital Gain (Non-Zero Values)")
            cg_nz = df_raw[df_raw["capital-gain"] > 0]["capital-gain"]
            fig = px.histogram(cg_nz, nbins=50, title="Capital Gain — Non-Zero Distribution",
                               color_discrete_sequence=[BLUE])
            apply_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Only {len(cg_nz):,} of {len(df_raw):,} records ({len(cg_nz)/len(df_raw)*100:.1f}%) "
                       f"have non-zero capital gain. Max = {int(cg_nz.max()):,}.")

        with col_b:
            section("Capital Loss (Non-Zero Values)")
            cl_nz = df_raw[df_raw["capital-loss"] > 0]["capital-loss"]
            fig2 = px.histogram(cl_nz, nbins=50, title="Capital Loss — Non-Zero Distribution",
                                color_discrete_sequence=["#f59e0b"])
            apply_theme(fig2)
            st.plotly_chart(fig2, use_container_width=True)
            st.caption(f"Only {len(cl_nz):,} records ({len(cl_nz)/len(df_raw)*100:.1f}%) "
                       f"report any capital loss.")

        section("Capital Gain by Income Class")
        fig3 = px.box(df_raw, x="income", y="capital-gain",
                      color="income", color_discrete_map=INCOME_COLORS,
                      title="Capital Gain by Income Class")
        apply_theme(fig3)
        st.plotly_chart(fig3, use_container_width=True)
        st.caption("Non-zero capital gain is strongly concentrated in the >$50K class. "
                   "This is confirmed by the high correlation between capital activity "
                   "and income in the correlation heatmap.")

    # ── Tab 5: Correlation ────────────────────────────────────────────────────
    with eda_tab[4]:
        section("Correlation Heatmap — Numerical Features")
        fig = chart_corr(df_raw, NUM_COLS_RAW,
                         title="Correlation Heatmap (Original Dataset)")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Age and educational-num show a moderate positive correlation. "
                   "Capital columns have near-zero correlation with most other features, "
                   "consistent with their sparse non-zero distribution.")

    # ── Tab 6: Scatter Plots ──────────────────────────────────────────────────
    with eda_tab[5]:
        section("Scatter Plot — Age vs Hours-per-Week")
        df_s = df_raw.sample(3000, random_state=42)
        fig = px.scatter(
            df_s, x="age", y="hours-per-week", color="income",
            color_discrete_map=INCOME_COLORS, opacity=0.5,
            title="Age vs Hours-per-Week (sample n=3,000, coloured by income)",
            labels={"age": "Age", "hours-per-week": "Hours per Week"},
        )
        apply_theme(fig, height=440)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("No strong linear relationship between age and hours worked. "
                   "Higher earners (amber) are more concentrated in the 35–60 age range.")

        section("Scatter Plot — Educational Years vs Age")
        fig2 = px.scatter(
            df_s, x="educational-num", y="age", color="income",
            color_discrete_map=INCOME_COLORS, opacity=0.5,
            title="Educational Years vs Age (sample n=3,000)",
            labels={"educational-num": "Educational Years (1–16)", "age": "Age"},
        )
        apply_theme(fig2, height=440)
        st.plotly_chart(fig2, use_container_width=True)
        st.caption(">$50K earners cluster at higher educational-num values (12–16), "
                   "confirming the strong education-income link across all age groups.")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — OUTLIER ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[4]:
    page_header("Outlier Analysis", "IQR-based detection on the cleaned dataset")

    section("IQR Methodology")
    st.markdown("""
The **Interquartile Range (IQR)** method identifies potential outliers using the following rules:

| Formula | Meaning |
|---|---|
| IQR = Q3 − Q1 | Range of the middle 50% of data |
| Lower bound = Q1 − 1.5 × IQR | Below this → potential outlier |
| Upper bound = Q3 + 1.5 × IQR | Above this → potential outlier |

**Limitation:** The IQR method assumes roughly symmetric distributions. For heavily skewed
variables like `capital_gain` (skewness > 11), it flags almost every non-zero value as an
outlier — even though these represent genuine financial events.
    """)

    # Compute IQR table from cleaned dataset
    iqr_df = iqr_summary(df_cln, NUM_COLS)

    section("IQR Outlier Summary — Cleaned Dataset")
    st.dataframe(
        iqr_df.style.background_gradient(subset=["Outlier %"], cmap="YlOrRd"),
        hide_index=True, use_container_width=True
    )

    # Interactive boxplot
    section("Interactive Boxplot")
    col_sel = st.selectbox("Select column", NUM_COLS, key="iqr_box")
    row = iqr_df[iqr_df["Column"] == col_sel].iloc[0]

    fig = px.box(df_cln, y=col_sel,
                 color_discrete_sequence=[BLUE], points=False,
                 title=f"Boxplot: {col_sel}  "
                       f"(outliers: {int(row['Outlier Count']):,} = {row['Outlier %']}%)")
    # Add fence lines
    fig.add_hline(y=row["Lower Bound"], line_dash="dot", line_color="#ef4444",
                  annotation_text=f"Lower: {row['Lower Bound']}")
    fig.add_hline(y=row["Upper Bound"], line_dash="dot", line_color="#ef4444",
                  annotation_text=f"Upper: {row['Upper Bound']}")
    apply_theme(fig, height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Decisions
    section("Outlier Retention Decisions")
    decisions = {
        "age":             ("Retained", "Extreme ages are biologically possible. "
                             "Dataset range: 17–90. No invalid records found."),
        "fnlwgt":          ("Retained", "Census sampling weight spans a wide range by design. "
                             "Wide IQR fences are expected."),
        "educational_num": ("Retained", "Values map 1-to-1 to education categories (1–16 scale). "
                             "No invalid entries."),
        "capital_gain":    ("Retained", "Q3 = 0, so every non-zero value is an IQR outlier. "
                             "These represent genuine investment income events."),
        "capital_loss":    ("Retained", "Same structure as capital_gain — real financial events."),
        "hours_per_week":  ("Retained", "Extreme values (e.g. 80–99 hrs/week) may reflect "
                             "self-employed individuals. All within legal bounds (1–99)."),
    }
    for col_name, (dec, reason) in decisions.items():
        st.markdown(f"**`{col_name}`** — ✅ **{dec}**: {reason}")

    warn("Removing outliers automatically would distort the dataset. All decisions above "
         "are based on domain knowledge and data inspection, not automated thresholds.")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — FEATURE ENGINEERING
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[5]:
    page_header("Feature Engineering",
                "Three new features derived from existing columns")

    info("All engineered features were created from `outputs/cleaned_adult.csv` and saved to "
         "`outputs/featured_adult.csv` (48,789 rows × 18 columns). "
         "No original columns were overwritten.")

    fe_tabs = st.tabs(["Age_Group", "Work_Hours_Category", "Capital_Gain_Indicator",
                       "Cross-Feature Analysis"])

    # ── Age_Group ─────────────────────────────────────────────────────────────
    with fe_tabs[0]:
        section("Age_Group")
        st.markdown("""
**Formula:**
```python
bins   = [0, 29, 44, 59, 100]
labels = ['Young Adult', 'Adult', 'Middle Aged', 'Senior']
df['Age_Group'] = pd.cut(df['age'], bins=bins, labels=labels, right=True)
```
**Purpose:** Converts continuous age into demographic life-stage brackets, enabling
group-level income comparisons that are more interpretable than raw age values.
        """)

        ag_order = ["Young Adult", "Adult", "Middle Aged", "Senior"]
        col_a, col_b = st.columns(2)
        with col_a:
            vc = df_fe["Age_Group"].value_counts().reindex(ag_order).reset_index()
            vc.columns = ["Age_Group", "Count"]
            vc["pct"] = (vc["Count"] / len(df_fe) * 100).round(1)
            fig = px.bar(vc, x="Age_Group", y="Count", color="Age_Group",
                         text=vc["pct"].apply(lambda x: f"{x}%"),
                         title="Age_Group Distribution",
                         color_discrete_sequence=px.colors.qualitative.Set2)
            fig.update_traces(textposition="outside")
            apply_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with col_b:
            fig2 = chart_feature_income_pct(df_fe, "Age_Group", ag_order,
                                            "Income % by Age_Group")
            st.plotly_chart(fig2, use_container_width=True)

        st.caption("Middle Aged (45–59) has the highest >$50K proportion (~35%). "
                   "Young Adults (17–29) have the lowest, consistent with career progression.")

        # Verification table
        st.markdown("**Category counts (verified against actual data):**")
        st.dataframe(
            df_fe["Age_Group"].value_counts().reindex(ag_order)
                              .reset_index()
                              .rename(columns={"Age_Group": "Category", "count": "Count"}),
            hide_index=True
        )

    # ── Work_Hours_Category ───────────────────────────────────────────────────
    with fe_tabs[1]:
        section("Work_Hours_Category")
        st.markdown("""
**Formula:**
```python
bins   = [0, 34, 44, 99]
labels = ['Part-time', 'Full-time', 'Overtime']
df['Work_Hours_Category'] = pd.cut(df['hours_per_week'], bins=bins, labels=labels, right=True)
```
**Thresholds** align with ILO / US Bureau of Labor Statistics definitions:
Part-time ≤34 hrs, Full-time 35–44 hrs, Overtime ≥45 hrs.
        """)

        wh_order = ["Part-time", "Full-time", "Overtime"]
        col_a, col_b = st.columns(2)
        with col_a:
            vc2 = df_fe["Work_Hours_Category"].value_counts().reindex(wh_order).reset_index()
            vc2.columns = ["Work_Hours_Category", "Count"]
            vc2["pct"] = (vc2["Count"] / len(df_fe) * 100).round(1)
            fig = px.bar(vc2, x="Work_Hours_Category", y="Count",
                         color="Work_Hours_Category",
                         text=vc2["pct"].apply(lambda x: f"{x}%"),
                         title="Work_Hours_Category Distribution",
                         color_discrete_sequence=px.colors.qualitative.Set2)
            fig.update_traces(textposition="outside")
            apply_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with col_b:
            fig2 = chart_feature_income_pct(df_fe, "Work_Hours_Category", wh_order,
                                            "Income % by Work_Hours_Category")
            st.plotly_chart(fig2, use_container_width=True)

        st.caption("Full-time workers dominate (55%). Overtime workers earn >$50K at nearly "
                   "double the rate of Part-time workers.")

    # ── Capital_Gain_Indicator ────────────────────────────────────────────────
    with fe_tabs[2]:
        section("Capital_Gain_Indicator")
        st.markdown("""
**Formula:**
```python
df['Capital_Gain_Indicator'] = (df['capital_gain'] > 0).astype(int)
```
**Values:** 1 = any capital gain reported · 0 = no capital gain.

**Purpose:** Separates the two conceptually distinct populations (investors vs non-investors).
Over 90% of records have zero capital gain — the raw column is too sparse for direct use.
        """)

        cgi_counts = df_fe["Capital_Gain_Indicator"].value_counts().sort_index()
        col_a, col_b = st.columns(2)
        with col_a:
            fig = px.bar(
                x=["No Gain (0)", "Has Gain (1)"],
                y=[int(cgi_counts.get(0, 0)), int(cgi_counts.get(1, 0))],
                color=["No Gain (0)", "Has Gain (1)"],
                color_discrete_sequence=[NAVY, "#f59e0b"],
                text=[f"{int(cgi_counts.get(0, 0)):,}", f"{int(cgi_counts.get(1, 0)):,}"],
                title="Capital_Gain_Indicator Distribution",
            )
            fig.update_traces(textposition="outside")
            apply_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with col_b:
            fig2 = chart_feature_income_pct(df_fe, "Capital_Gain_Indicator",
                                            title="Income % by Capital_Gain_Indicator")
            st.plotly_chart(fig2, use_container_width=True)

        st.caption(f"Only {int(cgi_counts.get(1,0)):,} ({int(cgi_counts.get(1,0))/len(df_fe)*100:.1f}%) "
                   f"have any capital gain. Among them, >$50K rate exceeds 70% — "
                   "the strongest single predictor among the engineered features.")

    # ── Cross-Feature ─────────────────────────────────────────────────────────
    with fe_tabs[3]:
        section(">50K Rate: Age_Group × Work_Hours_Category")
        pivot = (df_fe.groupby(["Age_Group", "Work_Hours_Category"], observed=True)
                 .apply(lambda x: (x["income"] == ">50K").mean() * 100)
                 .unstack())
        pivot = pivot.reindex(index=["Young Adult","Adult","Middle Aged","Senior"],
                              columns=["Part-time","Full-time","Overtime"])

        fig = px.imshow(
            pivot, text_auto=".1f",
            color_continuous_scale="YlOrRd",
            title=">50K Income Rate (%) by Age_Group × Work_Hours_Category",
            labels=dict(x="Work Hours Category", y="Age Group", color=">50K %"),
        )
        apply_theme(fig, height=380)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Middle Aged + Overtime produces the highest >$50K rate. "
                   "Both age and working hours independently contribute to income level.")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 7 — TRANSFORMATIONS & SCALING
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[6]:
    page_header("Transformations & Scaling",
                "log1p transformation, StandardScaler, MinMaxScaler")

    trans_tabs = st.tabs(["Log Transformation", "Feature Scaling", "Skewness Summary"])

    # ── Log Transformation ────────────────────────────────────────────────────
    with trans_tabs[0]:
        section("log1p Transformation — Why and How")
        st.markdown("""
`numpy.log1p(x) = log(1 + x)`

**Why log1p instead of log?**  
Over 90% of `capital_gain` and `capital_loss` values are **zero**. `log(0)` is undefined.
`log1p(0) = 0` — zero values map cleanly to zero, preserving the zero-inflation structure.

**Purpose:** Compress the extreme right tail of the distribution, reducing skewness
and making the non-zero values more comparable in scale.

**Applied to:** `capital_gain` and `capital_loss` only.  
**Not applied to:** `age`, `fnlwgt`, `educational_num`, `hours_per_week` — moderate or
bounded skewness does not warrant transformation.
        """)

        # Compute from featured CSV (actual values)
        cg_log = np.log1p(df_fe["capital_gain"])
        cl_log = np.log1p(df_fe["capital_loss"])

        col_a, col_b = st.columns(2)
        with col_a:
            section("capital_gain — Before & After")
            cg_nz   = df_fe[df_fe["capital_gain"] > 0]["capital_gain"]
            cg_log_nz = cg_log[df_fe["capital_gain"] > 0]
            fig = go.Figure()
            fig.add_trace(go.Histogram(
                x=cg_nz, name="Original (non-zero)",
                opacity=0.7, marker_color=NAVY, nbinsx=50))
            fig.update_layout(
                title=f"capital_gain — Original (skew={df_fe['capital_gain'].skew():.2f})",
                xaxis_title="Value", yaxis_title="Count")
            apply_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

            fig2 = go.Figure()
            fig2.add_trace(go.Histogram(
                x=cg_log_nz, name="log1p (non-zero)",
                opacity=0.7, marker_color=BLUE, nbinsx=50))
            fig2.update_layout(
                title=f"capital_gain_log — After (skew={cg_log.skew():.2f})",
                xaxis_title="log1p(Value)", yaxis_title="Count")
            apply_theme(fig2)
            st.plotly_chart(fig2, use_container_width=True)

        with col_b:
            section("capital_loss — Before & After")
            cl_nz   = df_fe[df_fe["capital_loss"] > 0]["capital_loss"]
            cl_log_nz = cl_log[df_fe["capital_loss"] > 0]
            fig3 = go.Figure()
            fig3.add_trace(go.Histogram(
                x=cl_nz, name="Original (non-zero)",
                opacity=0.7, marker_color="#7c3aed", nbinsx=50))
            fig3.update_layout(
                title=f"capital_loss — Original (skew={df_fe['capital_loss'].skew():.2f})",
                xaxis_title="Value", yaxis_title="Count")
            apply_theme(fig3)
            st.plotly_chart(fig3, use_container_width=True)

            fig4 = go.Figure()
            fig4.add_trace(go.Histogram(
                x=cl_log_nz, name="log1p (non-zero)",
                opacity=0.7, marker_color="#a855f7", nbinsx=50))
            fig4.update_layout(
                title=f"capital_loss_log — After (skew={cl_log.skew():.2f})",
                xaxis_title="log1p(Value)", yaxis_title="Count")
            apply_theme(fig4)
            st.plotly_chart(fig4, use_container_width=True)

        warn(
            "log1p reduces skewness in the **non-zero sub-population** significantly for "
            "capital_gain (11.89 → 3.11). The reduction for capital_loss is modest (4.57 → 4.30) "
            "because the zero-inflation remains dominant even after transformation. "
            "log1p does NOT remove zero-inflation — the spike at 0 persists in both columns."
        )

    # ── Feature Scaling ───────────────────────────────────────────────────────
    with trans_tabs[1]:
        section("StandardScaler")
        st.markdown("""
**Formula:** `z = (x − μ) / σ`

**Result:** Mean ≈ 0, Standard Deviation ≈ 1.

**Best for:** Approximately normally distributed data or algorithms sensitive to variance
(e.g. PCA, SVM, neural networks).

**Applied to:** `age`, `fnlwgt`, `educational_num`, `capital_gain`, `capital_loss`, `hours_per_week`

**Not applied to:** Target variable (`income`), encoded categorical columns.
        """)

        section("MinMaxScaler")
        st.markdown("""
**Formula:** `x_scaled = (x − x_min) / (x_max − x_min)`

**Result:** All values rescaled to [0, 1].

**Best for:** Bounded ranges, neural networks, or when preserving zero is important.
        """)

        # Interactive before/after comparison (computed from actual data)
        section("Before / After Scaling — Interactive Comparison")
        scale_col = st.selectbox(
            "Choose column to compare",
            ["age", "educational_num", "hours_per_week", "capital_gain"],
            key="scale_sel"
        )
        raw_vals = df_cln[scale_col].dropna()

        from sklearn.preprocessing import StandardScaler, MinMaxScaler
        ss = StandardScaler().fit_transform(raw_vals.values.reshape(-1, 1)).flatten()
        mm = MinMaxScaler().fit_transform(raw_vals.values.reshape(-1, 1)).flatten()

        fig = go.Figure()
        fig.add_trace(go.Histogram(x=raw_vals, name="Original",
                                   opacity=0.6, marker_color=NAVY, nbinsx=40))
        fig.add_trace(go.Histogram(x=ss, name="StandardScaler",
                                   opacity=0.6, marker_color=BLUE, nbinsx=40))
        fig.add_trace(go.Histogram(x=mm, name="MinMaxScaler",
                                   opacity=0.6, marker_color="#22c55e", nbinsx=40))
        fig.update_layout(
            barmode="overlay",
            title=f"{scale_col}: Original vs StandardScaler vs MinMaxScaler",
            xaxis_title="Value", yaxis_title="Count"
        )
        apply_theme(fig, height=420)
        st.plotly_chart(fig, use_container_width=True)

        # Stats table
        st.markdown("**Statistics comparison:**")
        stats_cmp = pd.DataFrame({
            "Statistic": ["Mean", "Std", "Min", "Max"],
            "Original":        [round(float(raw_vals.mean()),2), round(float(raw_vals.std()),2),
                                 round(float(raw_vals.min()),2),  round(float(raw_vals.max()),2)],
            "StandardScaler":  [round(float(np.mean(ss)),4), round(float(np.std(ss)),4),
                                 round(float(ss.min()),4),    round(float(ss.max()),4)],
            "MinMaxScaler":    [round(float(np.mean(mm)),4), round(float(np.std(mm)),4),
                                 round(float(mm.min()),4),    round(float(mm.max()),4)],
        })
        st.dataframe(stats_cmp, hide_index=True, use_container_width=True)
        st.caption("Scaling changes the range and spread but preserves the shape of "
                   "the distribution and the relative order of values.")

    # ── Skewness Summary ──────────────────────────────────────────────────────
    with trans_tabs[2]:
        section("Skewness Before and After Transformation")
        cg_log_all = np.log1p(df_fe["capital_gain"])
        cl_log_all = np.log1p(df_fe["capital_loss"])

        skew_cmp = pd.DataFrame({
            "Column":      ["capital_gain", "capital_gain (log1p)",
                             "capital_loss", "capital_loss (log1p)",
                             "age", "fnlwgt", "educational_num", "hours_per_week"],
            "Skewness":    [
                round(df_fe["capital_gain"].skew(), 4),
                round(float(cg_log_all.skew()), 4),
                round(df_fe["capital_loss"].skew(), 4),
                round(float(cl_log_all.skew()), 4),
                round(df_fe["age"].skew(), 4),
                round(df_fe["fnlwgt"].skew(), 4),
                round(df_fe["educational_num"].skew(), 4),
                round(df_fe["hours_per_week"].skew(), 4),
            ],
            "Transformed": ["No","Yes (log1p)","No","Yes (log1p)",
                             "No","No","No","No"],
        })
        skew_cmp["Shape"] = skew_cmp["Skewness"].apply(
            lambda s: "High right skew" if s > 1
                      else ("Moderate right skew" if 0.5 < s <= 1
                      else ("Approx. symmetric" if abs(s) <= 0.5
                      else "Left skew"))
        )
        st.dataframe(
            skew_cmp.style.background_gradient(subset=["Skewness"], cmap="RdYlGn_r"),
            hide_index=True, use_container_width=True
        )

        fig = px.bar(
            skew_cmp, x="Column", y="Skewness",
            color="Transformed",
            color_discrete_map={"No": NAVY, "Yes (log1p)": "#22c55e"},
            title="Skewness Comparison — Original vs Transformed",
        )
        fig.add_hline(y=1,  line_dash="dot", line_color="#ef4444",
                      annotation_text="High skew threshold (1.0)")
        fig.add_hline(y=-1, line_dash="dot", line_color="#ef4444")
        apply_theme(fig, height=400)
        st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 8 — COMPARATIVE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[7]:
    page_header("Comparative Analysis",
                "Three-stage comparison: Original → Cleaned → Feature-Engineered")

    section("Stage Definitions")
    c1, c2, c3 = st.columns(3)
    for col_ui, label, detail, badge in [
        (c1, "Stage A — Original",
         f"{df_raw.shape[0]:,} rows · {df_raw.shape[1]} cols\nRaw data, '?' placeholders",
         "badge-blue"),
        (c2, "Stage B — Cleaned",
         f"{df_cln.shape[0]:,} rows · {df_cln.shape[1]} cols\nImputed, deduped, normalised",
         "badge-green"),
        (c3, "Stage C — Featured",
         f"{df_fe.shape[0]:,} rows · {df_fe.shape[1]} cols\n+3 engineered features",
         "badge-orange"),
    ]:
        col_ui.markdown(
            f'<div class="kpi-card"><span class="badge {badge}">{label}</span>'
            f'<div style="font-size:0.85rem;color:#475569;margin-top:8px;">'
            f'{detail.replace(chr(10),"<br>")}</div></div>',
            unsafe_allow_html=True
        )

    # Main comparison table
    section("Dimension Comparison Table")
    q_raw_total = int(count_question_marks(df_raw).sum())
    dim_cmp = pd.DataFrame({
        "Metric": ["Total Rows", "Total Columns", "NaN Values",
                   "'?' Placeholders", "Duplicate Rows",
                   "Engineered Features", "Scaled Feature Columns",
                   "Log-Transformed Columns"],
        "Stage A — Original":    [f"{df_raw.shape[0]:,}", df_raw.shape[1],
                                   int(df_raw.isnull().sum().sum()),
                                   f"{q_raw_total:,}", int(df_raw.duplicated().sum()),
                                   0, 0, 0],
        "Stage B — Cleaned":     [f"{df_cln.shape[0]:,}", df_cln.shape[1],
                                   int(df_cln.isnull().sum().sum()),
                                   0, 0, 0, 0, 0],
        "Stage C — Featured":    [f"{df_fe.shape[0]:,}", df_fe.shape[1],
                                   int(df_fe.isnull().sum().sum()),
                                   0, 0, 3, 12, 2],
    })
    st.dataframe(dim_cmp, hide_index=True, use_container_width=True)

    # Row count chart
    section("Row Count Across Stages")
    fig = px.bar(
        x=["Stage A\nOriginal", "Stage B\nCleaned", "Stage C\nFeatured"],
        y=[df_raw.shape[0], df_cln.shape[0], df_fe.shape[0]],
        color=["Stage A", "Stage B", "Stage C"],
        color_discrete_sequence=[NAVY, BLUE, "#22c55e"],
        text=[f"{n:,}" for n in [df_raw.shape[0], df_cln.shape[0], df_fe.shape[0]]],
        title="Row Count Across Three Processing Stages",
    )
    fig.update_traces(textposition="outside")
    apply_theme(fig)
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"53 rows removed (0.1% of original). "
               f"Stage C has the same row count as Stage B — "
               f"feature engineering adds columns, not rows.")

    # Numerical statistics comparison
    section("Numerical Statistics — Stage A vs Stage B")
    df_raw_r = df_raw.rename(columns=lambda c: c.replace("-", "_"))
    stats_rows = []
    for col in NUM_COLS:
        s_a = df_raw_r[col]
        s_b = df_cln[col]
        stats_rows.append({
            "Column": col,
            "A Mean": round(float(s_a.mean()), 2), "A Std": round(float(s_a.std()), 2),
            "A Skew": round(float(s_a.skew()), 3),
            "B Mean": round(float(s_b.mean()), 2), "B Std": round(float(s_b.std()), 2),
            "B Skew": round(float(s_b.skew()), 3),
            "Mean Δ": round(float(s_b.mean() - s_a.mean()), 3),
        })
    stats_df = pd.DataFrame(stats_rows)
    st.dataframe(stats_df, hide_index=True, use_container_width=True)
    st.caption("Statistical differences between Stage A and Stage B are negligible — "
               "only 53 rows were removed (0.1%), so the distributions are nearly identical.")

    # Skewness: before vs after transformation
    section("Skewness Reduction — Transformation Impact")
    cg_log = np.log1p(df_fe["capital_gain"])
    cl_log = np.log1p(df_fe["capital_loss"])

    skew_data = {
        "capital_gain (original)": df_fe["capital_gain"].skew(),
        "capital_gain_log":        float(cg_log.skew()),
        "capital_loss (original)": df_fe["capital_loss"].skew(),
        "capital_loss_log":        float(cl_log.skew()),
    }
    fig2 = px.bar(
        x=list(skew_data.keys()), y=list(skew_data.values()),
        color=list(skew_data.keys()),
        color_discrete_sequence=[NAVY, "#22c55e", "#7c3aed", "#a855f7"],
        text=[f"{v:.2f}" for v in skew_data.values()],
        title="Skewness Before vs After log1p Transformation",
        labels={"x": "Column", "y": "Skewness"},
    )
    fig2.update_traces(textposition="outside")
    fig2.add_hline(y=1, line_dash="dot", line_color="#ef4444",
                   annotation_text="Threshold = 1.0")
    apply_theme(fig2)
    st.plotly_chart(fig2, use_container_width=True)

    # Discussion
    section("Discussion")
    st.markdown("""
**What improved:**
- All 6,465 '?' missing-value placeholders were resolved through mode imputation.
- 53 duplicate records were removed.
- `capital_gain` skewness reduced from **11.89 → 3.11** via log1p transformation.
- Three engineered features add interpretable group-level structure.

**What remained unchanged:**
- The fundamental statistical properties of non-capital columns changed minimally
  between Stage A and Stage B (only 0.1% of rows were removed).
- Income class imbalance (~76% ≤$50K) persists throughout — it reflects the population.
- All original column values are preserved.

**Limitations:**
- Mode imputation for `workclass` and `occupation` introduces a slight bias toward dominant categories.
- `capital_loss` skewness reduction is modest (4.57 → 4.30) — zero-inflation remains dominant.
- One-hot encoding expands the feature space to 100+ columns — dimensionality management
  would be needed before modelling.
- Dataset reflects 1994 US Census data — findings should not be generalised to current demographics.
    """)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 9 — ABOUT PROJECT
# ═══════════════════════════════════════════════════════════════════════════════
elif page == PAGES[8]:
    page_header("About This Project",
                "Academic Data Science Assignment — Data Preprocessing, EDA & Feature Engineering")

    col_a, col_b = st.columns([2, 1])
    with col_a:
        section("Project Information")
        st.markdown("""
| Item | Detail |
|---|---|
| **Project Title** | Adult Census Income — Data Preprocessing, EDA & Feature Engineering |
| **Course** | Data Science |
| **Assignment Type** | Academic Midterm/Assignment |
| **Dataset** | Adult Census Income (Kaggle, 1994 US Census) |
| **Dataset URL** | https://www.kaggle.com/datasets/wenruliu/adult-income-dataset |
| **Submission** | 26 November 2026 |
| **Python Version** | 3.13.17 |
        """)

    with col_b:
        section("Dataset Quick Facts")
        st.metric("Original Rows", f"{df_raw.shape[0]:,}")
        st.metric("Original Columns", df_raw.shape[1])
        st.metric("Target Variable", "income")
        pct_low = df_raw["income"].value_counts(normalize=True).get("<=50K", 0) * 100
        st.metric("Class Imbalance", f"≤50K: {pct_low:.1f}%")

    section("Academic Objectives")
    objectives = [
        "Select and understand a real-world dataset with enough structure for meaningful preprocessing.",
        "Identify and handle missing values, duplicates, inconsistent entries, and data-quality issues.",
        "Use descriptive statistics and visualisations to perform Exploratory Data Analysis (EDA).",
        "Apply appropriate scaling and transformation techniques to numerical features where relevant.",
        "Create useful features through feature engineering and justify their relevance.",
        "Conduct a second EDA and compare the dataset before and after applied techniques.",
        "Communicate the complete workflow through a reproducible Jupyter Notebook and a structured Word report.",
    ]
    for i, obj in enumerate(objectives, 1):
        st.markdown(f"**{i}.** {obj}")

    section("Technologies Used")
    tech_data = [
        ("Python", "3.13.17", "Core programming language"),
        ("Pandas", "3.1.1",   "Data manipulation and cleaning"),
        ("NumPy",  "2.5.5",   "Numerical operations and log transformation"),
        ("Matplotlib", "3.11.2", "Static chart generation (notebook)"),
        ("Seaborn", "0.13.2", "Statistical visualisation (notebook)"),
        ("Scikit-learn", "1.9.1", "StandardScaler, MinMaxScaler"),
        ("Jupyter Notebook", "7.6.5", "Interactive analysis environment"),
        ("Streamlit", "1.67.0", "This interactive dashboard"),
        ("Plotly", "7.1.0", "Interactive dashboard charts"),
        ("python-docx", "—", "Word report generation"),
    ]
    tech_df = pd.DataFrame(tech_data, columns=["Library", "Version", "Purpose"])
    st.dataframe(tech_df, hide_index=True, use_container_width=True)

    section("Processing Workflow")
    workflow = [
        ("Dataset Inspection",   "Load, inspect shape, types, memory, missing values, duplicates"),
        ("EDA-I",                "13 charts on original data: distributions, boxplots, heatmap, scatter"),
        ("Data Cleaning",        "Replace '?', strip whitespace, mode imputation, deduplicate"),
        ("Preprocessing",        "Binary encoding (income, gender), OHE (7 categorical columns)"),
        ("Feature Scaling",      "StandardScaler + MinMaxScaler on 6 continuous numerical columns"),
        ("Transformation",       "log1p applied to capital_gain and capital_loss"),
        ("Feature Engineering",  "Age_Group, Work_Hours_Category, Capital_Gain_Indicator"),
        ("EDA-II",               "Updated statistics, transformed/engineered feature analysis"),
        ("Comparative Analysis", "Three-stage comparison: original → cleaned → featured"),
    ]
    for step, desc in workflow:
        st.markdown(f"**{step}:** {desc}")

    section("Important Limitations")
    limitations = [
        "The dataset reflects 1994 US Census data and cannot be generalised to current demographics or non-US populations.",
        "Mode imputation for `workclass` and `occupation` introduces bias toward the dominant category. Missing rows show a notably lower >50K rate (~9.5% vs 23.9%), suggesting MNAR (missing not at random).",
        "The income class imbalance (76% vs 24%) should be addressed before any classification task.",
        "log1p transformation reduces skewness in the non-zero sub-population but does not resolve the fundamental zero-inflation in capital columns.",
        "One-hot encoding expands the feature space to 100+ columns — dimensionality management would be required before modelling.",
        "`fnlwgt` is a census sampling weight, not a direct individual attribute.",
    ]
    for lim in limitations:
        st.markdown(f"- {lim}")

    warn("**Machine learning model training was outside the scope of this assignment.** "
         "No predictive models have been trained, evaluated, or deployed.")

    section("Dataset Source and References")
    refs = [
        "[1] Adult Census Income Dataset — Kaggle. https://www.kaggle.com/datasets/wenruliu/adult-income-dataset",
        "[2] Dua, D. and Graff, C. (2019). UCI Machine Learning Repository. http://archive.ics.uci.edu/ml",
        "[3] McKinney, W. (2017). Python for Data Analysis. O'Reilly Media.",
        "[4] Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. JMLR 12, 2825–2830.",
        "[5] Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. CiSE 9(3), 90–95.",
        "[6] Waskom, M. L. (2021). seaborn: statistical data visualization. JOSS 6(60), 3021.",
    ]
    for ref in refs:
        st.markdown(f"- {ref}")

    success("Project deliverables: `notebooks/Adult_Income_Data_Science_Final.ipynb` · "
            "`Adult_Income_Data_Science_Report.docx` · This Streamlit dashboard")
