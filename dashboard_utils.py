"""
dashboard_utils.py
Shared data-loading, computation, and chart helpers for the Adult Census Income
Streamlit dashboard.  All functions are read-only — no CSV is ever written.
"""

from __future__ import annotations
import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ── Paths ────────────────────────────────────────────────────────────────────
# PROJECT_ROOT is the directory that contains app.py
PROJECT_ROOT = Path(__file__).resolve().parent

RAW_PATH  = PROJECT_ROOT / "dataset"  / "adult.csv"
CLN_PATH  = PROJECT_ROOT / "outputs"  / "cleaned_adult.csv"
FE_PATH   = PROJECT_ROOT / "outputs"  / "featured_adult.csv"
DIR_BEFORE  = PROJECT_ROOT / "outputs" / "before_cleaning"
DIR_AFTER   = PROJECT_ROOT / "outputs" / "after_cleaning"
DIR_FE      = PROJECT_ROOT / "outputs" / "after_feature_engineering"
DIR_TRANS   = PROJECT_ROOT / "outputs" / "after_transformation"

# ── Brand colours ─────────────────────────────────────────────────────────────
NAVY    = "#1a3a5c"
BLUE    = "#2563a8"
LBLUE   = "#3b82f6"
SILVER  = "#e2e8f0"
BG      = "#f7f9fc"
INCOME_COLORS = {"<=50K": "#3b82f6", ">50K": "#f59e0b"}

# ── Data loading (cached) ─────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_raw() -> pd.DataFrame:
    """Load original dataset (read-only)."""
    return pd.read_csv(RAW_PATH)

@st.cache_data(show_spinner=False)
def load_cleaned() -> pd.DataFrame:
    return pd.read_csv(CLN_PATH)

@st.cache_data(show_spinner=False)
def load_featured() -> pd.DataFrame:
    return pd.read_csv(FE_PATH)

# ── KPI helpers ───────────────────────────────────────────────────────────────

def kpi_html(icon: str, value: str, label: str) -> str:
    return (
        f'<div class="kpi-card" style="width:100%;">'
        f'<div class="kpi-icon">{icon}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-label">{label}</div>'
        f'</div>'
    )

# ── Styling helpers ───────────────────────────────────────────────────────────

def section(title: str):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)

def info(text: str):
    st.markdown(f'<div class="info-box">ℹ️ {text}</div>', unsafe_allow_html=True)

def warn(text: str):
    st.markdown(f'<div class="warn-box">⚠️ {text}</div>', unsafe_allow_html=True)

def success(text: str):
    st.markdown(f'<div class="success-box">✅ {text}</div>', unsafe_allow_html=True)

def page_header(title: str, subtitle: str = ""):
    sub_html = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f'<div class="dash-header"><h1>{title}</h1>{sub_html}</div>',
        unsafe_allow_html=True
    )

# ── Plotly theme helper ────────────────────────────────────────────────────────

def apply_theme(fig: go.Figure, height: int = 400) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Segoe UI, system-ui, sans-serif", color="#374151"),
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(
            bgcolor="rgba(255,255,255,0.9)",
            bordercolor="#e2e8f0",
            borderwidth=1,
        ),
    )
    fig.update_xaxes(
        showgrid=True, gridcolor="#f1f5f9",
        linecolor="#e2e8f0", linewidth=1
    )
    fig.update_yaxes(
        showgrid=True, gridcolor="#f1f5f9",
        linecolor="#e2e8f0", linewidth=1
    )
    return fig

# ── Missing-value helpers ─────────────────────────────────────────────────────

def count_question_marks(df: pd.DataFrame) -> pd.Series:
    """Count '?' placeholders per column (original dataset)."""
    return pd.Series(
        {col: int((df[col].astype(str).str.strip() == "?").sum())
         for col in df.columns}
    )

# ── IQR outlier helper ────────────────────────────────────────────────────────

def iqr_summary(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    rows = []
    for col in cols:
        q1  = float(df[col].quantile(0.25))
        q3  = float(df[col].quantile(0.75))
        iqr = q3 - q1
        lb  = q1 - 1.5 * iqr
        ub  = q3 + 1.5 * iqr
        n_out = int(((df[col] < lb) | (df[col] > ub)).sum())
        rows.append({
            "Column": col,
            "Min": round(df[col].min(), 1),
            "Q1": round(q1, 1),
            "Median": round(float(df[col].median()), 1),
            "Q3": round(q3, 1),
            "Max": round(df[col].max(), 1),
            "IQR": round(iqr, 1),
            "Lower Bound": round(lb, 1),
            "Upper Bound": round(ub, 1),
            "Outlier Count": n_out,
            "Outlier %": round(n_out / len(df) * 100, 2),
        })
    return pd.DataFrame(rows)

# ── Chart: income distribution ────────────────────────────────────────────────

def chart_income_dist(df: pd.DataFrame, title: str = "Income Distribution") -> go.Figure:
    vc = df["income"].value_counts().reset_index()
    vc.columns = ["income", "count"]
    vc["pct"] = (vc["count"] / vc["count"].sum() * 100).round(1)
    fig = px.bar(
        vc, x="income", y="count",
        color="income",
        color_discrete_map=INCOME_COLORS,
        text=vc["pct"].apply(lambda x: f"{x}%"),
        title=title,
        labels={"income": "Income Class", "count": "Count"},
    )
    fig.update_traces(textposition="outside")
    return apply_theme(fig)

# ── Chart: histogram ──────────────────────────────────────────────────────────

def chart_histogram(df: pd.DataFrame, col: str,
                    color_col: str | None = None,
                    title: str = "") -> go.Figure:
    kwargs = dict(x=col, title=title or col,
                  nbins=40, opacity=0.8,
                  color_discrete_sequence=[BLUE])
    if color_col:
        kwargs["color"] = color_col
        kwargs["color_discrete_map"] = INCOME_COLORS
        kwargs["barmode"] = "overlay"
    fig = px.histogram(df, **kwargs)
    return apply_theme(fig)

# ── Chart: boxplot ────────────────────────────────────────────────────────────

def chart_box(df: pd.DataFrame, col: str, title: str = "") -> go.Figure:
    fig = px.box(df, y=col, title=title or col,
                 color_discrete_sequence=[BLUE], points=False)
    return apply_theme(fig)

# ── Chart: correlation heatmap ────────────────────────────────────────────────

def chart_corr(df: pd.DataFrame, cols: list[str], title: str = "Correlation Heatmap") -> go.Figure:
    corr = df[cols].corr().round(2)
    fig = go.Figure(go.Heatmap(
        z=corr.values, x=corr.columns.tolist(), y=corr.index.tolist(),
        colorscale="RdBu", zmid=0,
        text=corr.values.round(2),
        texttemplate="%{text}",
        textfont={"size": 10},
        colorbar=dict(title="r"),
    ))
    fig.update_layout(title=title)
    return apply_theme(fig, height=480)

# ── Chart: grouped bar (feature vs income %) ─────────────────────────────────

def chart_feature_income_pct(df: pd.DataFrame,
                              feature: str,
                              order: list[str] | None = None,
                              title: str = "") -> go.Figure:
    grp = (df.groupby([feature, "income"], observed=True)
             .size().unstack(fill_value=0))
    pct = grp.div(grp.sum(axis=1), axis=0) * 100
    if order:
        pct = pct.reindex([o for o in order if o in pct.index])
    pct = pct.reset_index().melt(id_vars=feature,
                                  var_name="income",
                                  value_name="pct")
    fig = px.bar(
        pct, x=feature, y="pct", color="income",
        barmode="group",
        color_discrete_map=INCOME_COLORS,
        title=title or f"Income % by {feature}",
        labels={feature: feature.replace("_", " "),
                "pct": "Percentage (%)", "income": "Income"},
    )
    return apply_theme(fig)

# ── Skewness table ────────────────────────────────────────────────────────────

def skewness_table(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    rows = []
    for col in cols:
        s = float(df[col].skew())
        shape = ("High right skew" if s > 1
                 else "Moderate right skew" if 0.5 < s <= 1
                 else "Approx. symmetric" if abs(s) <= 0.5
                 else "Left skew")
        rows.append({"Column": col, "Skewness": round(s, 4), "Shape": shape})
    return pd.DataFrame(rows)

# ── CSV download helper ───────────────────────────────────────────────────────

def csv_download_button(df: pd.DataFrame, filename: str, label: str = "⬇ Download CSV"):
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(label=label, data=csv_bytes,
                       file_name=filename, mime="text/csv")
