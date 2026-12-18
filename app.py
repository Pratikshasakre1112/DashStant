
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import time

from modules.data_loader import load_dataset
from modules.data_cleaner import clean_dataset
from modules.data_profiler import profile_dataset
from modules.analytics_engine import (
    infer_kpis, generate_insights, answer_question, what_if
)
from modules.sql_engine import run_sql
from modules.report_generator import excel_report, pdf_report


# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="DashStand | Analytics Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# PREMIUM UI DESIGN
# =====================================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(ellipse at top left, #10264a 0%, transparent 45%),
        linear-gradient(135deg, #07111f, #0b1730 55%, #101b35);
    color: #eaf2ff;
}

[data-testid="stHeader"] {
    background: rgba(7,17,31,0.85);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0b1427,#101e38);
    border-right: 1px solid #243c60;
}

[data-testid="stSidebar"] * {
    color: #dceaff;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1,h2,h3,h4,p,label {
    color: #eaf2ff;
}

.brand {
    text-align: center;
    padding: 15px 10px 30px 10px;
}

.brand-name {
    font-size: 34px;
    font-weight: 900;
    letter-spacing: 1px;
    color: white;
}

.brand-name span {
    color: #38bdf8;
}

.brand-tag {
    font-size: 12px;
    color: #8ba9d0;
    letter-spacing: 2px;
}

.hero {
    padding: 35px;
    border-radius: 22px;
    background: linear-gradient(120deg,#102b55,#174b83,#30236d);
    border: 1px solid #37669d;
    box-shadow: 0 15px 45px rgba(0,0,0,.25);
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 34px;
    font-weight: 850;
    margin-bottom: 8px;
    color: white;
}

.hero p {
    color: #c4dcfa;
    font-size: 15px;
}

.section-title {
    font-size: 21px;
    font-weight: 800;
    margin: 20px 0 12px 0;
    color: #eaf4ff;
}

.upload-panel {
    background: linear-gradient(145deg,#102341,#142e50);
    border: 1px solid #315982;
    border-radius: 22px;
    padding: 25px;
    text-align: center;
    box-shadow: 0 12px 35px rgba(0,0,0,.2);
}

.upload-icon {
    font-size: 48px;
    color: #38bdf8;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#122744,#1a3558);
    border: 1px solid #315982;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 8px 25px rgba(0,0,0,.15);
}

[data-testid="stMetricLabel"] {
    color: #9fc5ed !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 850;
    font-size: 27px;
}

[data-testid="stMetricDelta"] {
    color: #5ee6b0 !important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
.stTextInput input,
.stTextArea textarea {
    background: #142744;
    color: white;
    border-color: #315982;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(100deg,#0284c7,#4f46e5);
    color: white;
    border: 1px solid #4b91d0;
    border-radius: 10px;
    font-weight: 750;
    padding: 10px 18px;
    transition: .2s;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(100deg,#0ea5e9,#7c3aed);
    color: white;
    border: 1px solid #93c5fd;
    transform: translateY(-2px);
}

[data-testid="stFileUploader"] {
    background: #122744;
    border: 1px dashed #4b91d0;
    border-radius: 15px;
    padding: 12px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #315982;
    border-radius: 12px;
}

hr {
    border-color: #29466b;
}

.sidebar-brand {
    text-align: center;
    padding: 20px 10px;
    background: linear-gradient(135deg,#123d71,#382779);
    border-radius: 16px;
    margin-bottom: 22px;
}

.sidebar-brand h2 {
    color: white;
    font-size: 25px;
    margin: 0;
}

.sidebar-brand p {
    color: #b8d9fa;
    font-size: 10px;
    letter-spacing: 1.5px;
    margin-top: 6px;
}

.info-card {
    background: #122744;
    border: 1px solid #315982;
    border-radius: 14px;
    padding: 17px;
    margin-bottom: 12px;
}

.info-card h4 {
    color: #67d5ff;
    margin-bottom: 5px;
}

.footer {
    text-align: center;
    padding: 25px 10px 5px;
    margin-top: 45px;
    border-top: 1px solid #29466b;
    color: #91a9c9;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "raw_df": None,
    "clean_df": None,
    "clean_summary": None,
    "active_upload": None,
    "page": "Home"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def current_df():
    if st.session_state.clean_df is not None:
        return st.session_state.clean_df
    return st.session_state.raw_df


def require_data():
    df = current_df()
    if df is None:
        st.warning("Please upload a dataset or load a sample dataset first.")
    return df


def page_heading(title, subtitle):
    st.markdown(f"""
    <div class="hero">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def brand():
    st.markdown("""
    <div class="brand">
        <div class="brand-name">Dash<span>Stant</span></div>
        <div class="brand-tag">ZERO-SETUP ANALYTICS • INSTANT INSIGHTS</div>
    </div>
    """, unsafe_allow_html=True)


def load_new_data(df, name="Dataset"):
    st.session_state.raw_df = df
    st.session_state.clean_df = None
    st.session_state.clean_summary = None
    st.session_state.active_upload = name


def analyze_animation():
    progress = st.progress(0)
    status = st.empty()

    steps = [
        "Loading Data",
        "Checking Data Quality",
        "Running Statistical Analysis",
        "Generating Insights"
    ]

    for i, step in enumerate(steps):
        status.markdown(f"**{step}...**")
        progress.progress(int((i + 1) * 25))
        time.sleep(0.2)

    status.success("Analysis completed successfully!")


def plot_style(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#dbeafe"),
        margin=dict(l=20, r=20, t=55, b=25)
    )
    return fig


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <h2>📊 DashStand</h2>
        <p>ANALYTICS STUDIO</p>
    </div>
    """, unsafe_allow_html=True)

    st.caption("WORKSPACE")

    pages = [
        "Home",
        "Executive Dashboard",
        "Upload & Data Health",
        "Clean Data",
        "Explore & Dashboard",
        "Ask Your Data",
        "Insights & Recommendations",
        "SQL Explorer",
        "What-if Simulator",
        "Report Center"
    ]

    page = st.radio(
        "Navigation",
        pages,
        key="page",
        label_visibility="collapsed"
    )

    st.divider()

    if current_df() is not None:
        st.success("Dataset Connected")
        st.caption(
            f"{len(current_df()):,} records · "
            f"{len(current_df().columns)} columns"
        )
    else:
        st.info("Waiting for dataset")

    if st.button("Reset Workspace", use_container_width=True):
        st.session_state.raw_df = None
        st.session_state.clean_df = None
        st.session_state.clean_summary = None
        st.session_state.active_upload = None
        st.session_state.page = "Home"
        st.rerun()

    st.divider()
    st.caption("Python · Pandas · Plotly · SQLite")


# =====================================================
# HOME / UPLOAD LANDING PAGE
# =====================================================

if page == "Home":

    brand()

    st.markdown("""
    <div class="upload-panel">
        <div class="upload-icon">⬆</div>
        <h2>Drop your data here</h2>
        <p style="color:#9fc5ed">
            Upload your CSV or Excel file and turn raw data into insights.
        </p>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Browse your files",
        type=["csv", "xlsx", "xls"],
        key="home_upload"
    )

    if uploaded is not None:
        signature = f"{uploaded.name}_{uploaded.size}"

        if signature != st.session_state.active_upload:
            try:
                df = load_dataset(uploaded)
                load_new_data(df, signature)
                analyze_animation()
                st.success(f"{uploaded.name} is ready for analysis!")
            except Exception as e:
                st.error(f"Unable to load file: {e}")

    st.markdown('<div class="section-title">Or Explore with Sample Data</div>',
                unsafe_allow_html=True)

    samples = {
        "Retail Sales": "sample_sales.csv",
        "Customer Analysis": "sample_customers.csv",
        "Inventory": "sample_inventory.xlsx"
    }

    c1, c2 = st.columns([2, 1])

    with c1:
        choice = st.selectbox("Choose a sample dataset", list(samples))

    with c2:
        st.write("")
        st.write("")
        if st.button("Load Sample Dataset", use_container_width=True):
            path = Path("data") / samples[choice]
            try:
                if path.suffix == ".xlsx":
                    df = pd.read_excel(path)
                else:
                    df = pd.read_csv(path)

                load_new_data(df, f"sample_{samples[choice]}")
                analyze_animation()
                st.success(f"{choice} dataset loaded!")
            except Exception as e:
                st.error(str(e))

    if current_df() is not None:
        st.divider()
        df = current_df()

        st.subheader("Your Dataset is Ready")

        a, b, c = st.columns(3)
        a.metric("Total Records", f"{len(df):,}")
        b.metric("Total Columns", len(df.columns))
        c.metric("Dataset Status", "Ready")

        st.dataframe(df.head(8), use_container_width=True)

        if st.button("Open Executive Dashboard", type="primary"):
            st.session_state.page = "Executive Dashboard"
            st.rerun()

    st.divider()

    st.subheader("From Raw Data to Business Decisions")

    a, b, c = st.columns(3)

    with a:
        st.markdown("""
        <div class="info-card">
            <h4>01 · Upload</h4>
            Import CSV and Excel datasets with ease.
        </div>
        """, unsafe_allow_html=True)

    with b:
        st.markdown("""
        <div class="info-card">
            <h4>02 · Analyze</h4>
            Discover patterns, KPIs and data quality.
        </div>
        """, unsafe_allow_html=True)

    with c:
        st.markdown("""
        <div class="info-card">
            <h4>03 · Report</h4>
            Export insights and analytical reports.
        </div>
        """, unsafe_allow_html=True)


# =====================================================
# EXECUTIVE DASHBOARD
# =====================================================

elif page == "Executive Dashboard":

    page_heading(
        "Executive Dashboard",
        "A business overview of your uploaded dataset."
    )

    df = require_data()

    if df is not None:

        profile = profile_dataset(df)
        spec = infer_kpis(df)
        numeric = spec["numeric"]
        cats = spec["categorical"]

        if numeric:
            main_metric = numeric[0]
            total = df[main_metric].sum()
            average = df[main_metric].mean()
        else:
            main_metric = None
            total = 0
            average = 0

        a, b, c, d = st.columns(4)

        a.metric("Total Records", f"{len(df):,}")
        b.metric("Total Columns", len(df.columns))
        c.metric("Data Quality", f"{profile['quality_score']}/100")
        d.metric("Duplicate Rows", f"{profile['duplicates']:,}")

        e, f, g = st.columns(3)

        e.metric("Total " + (main_metric or "Numeric Data"),
                 f"{total:,.2f}" if main_metric else "N/A")
        f.metric("Average Value",
                 f"{average:,.2f}" if main_metric else "N/A")
        g.metric("Missing Cells", f"{profile['missing']:,}")

        st.divider()
        st.subheader("Business Performance Overview")

        if numeric:

            left, middle, right = st.columns(3)

            with left:
                metric = st.selectbox(
                    "Choose metric",
                    numeric,
                    key="executive_metric"
                )

            with middle:
                st.metric("Selected Total", f"{df[metric].sum():,.2f}")

            with right:
                st.metric("Selected Average", f"{df[metric].mean():,.2f}")

            if cats:
                cat = cats[0]

                agg = (
                    df.groupby(cat, dropna=False)[metric]
                    .sum()
                    .reset_index()
                    .sort_values(metric, ascending=False)
                    .head(12)
                )

                col1, col2 = st.columns(2)

                with col1:
                    fig = px.bar(
                        agg, x=cat, y=metric,
                        title=f"{metric} by {cat}"
                    )
                    st.plotly_chart(plot_style(fig), use_container_width=True)

                with col2:
                    fig = px.pie(
                        agg, names=cat, values=metric,
                        hole=0.55,
                        title=f"{metric} Contribution"
                    )
                    st.plotly_chart(plot_style(fig), use_container_width=True)

            fig = px.histogram(
                df, x=metric, nbins=25,
                title=f"{metric} Distribution"
            )
            st.plotly_chart(plot_style(fig), use_container_width=True)

        if len(numeric) >= 2:
            fig = px.imshow(
                df[numeric].corr(),
                text_auto=".2f",
                title="Correlation Analysis",
                aspect="auto"
            )
            st.plotly_chart(plot_style(fig), use_container_width=True)

        st.subheader("Key Business Insights")

        for item in generate_insights(df):
            st.markdown(f"- {item}")


# =====================================================
# UPLOAD & DATA HEALTH
# =====================================================

elif page == "Upload & Data Health":

    page_heading(
        "Data Health Report",
        "Understand the quality and structure of your dataset."
    )

    uploaded = st.file_uploader(
        "Upload CSV or Excel",
        type=["csv", "xlsx", "xls"],
        key="health_upload"
    )

    if uploaded is not None:
        signature = f"{uploaded.name}_{uploaded.size}"

        if signature != st.session_state.active_upload:
            try:
                df = load_dataset(uploaded)
                load_new_data(df, signature)
                st.success("Dataset uploaded successfully!")
            except Exception as e:
                st.error(str(e))

    df = st.session_state.raw_df

    if df is not None:

        profile = profile_dataset(df)
        score = profile["quality_score"]

        st.subheader("Data Health Report")

        left, right = st.columns([1, 3])

        with left:
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score,
                title={"text": "Quality Score"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#38bdf8"},
                    "bgcolor": "#142744",
                    "steps": [
                        {"range": [0, 40], "color": "#612c3b"},
                        {"range": [40, 70], "color": "#725c2b"},
                        {"range": [70, 100], "color": "#174d58"}
                    ]
                }
            ))
            st.plotly_chart(plot_style(fig, 280), use_container_width=True)

        with right:
            a, b, c = st.columns(3)
            a.metric("Total Rows", f"{profile['rows']:,}")
            b.metric("Total Columns", f"{profile['columns']:,}")
            c.metric("Missing Cells", f"{profile['missing']:,}")

            a, b, c = st.columns(3)
            a.metric("Duplicate Rows", f"{profile['duplicates']:,}")
            b.metric("Numeric Columns",
                     len(df.select_dtypes(include=np.number).columns))
            c.metric("Text Columns",
                     len(df.select_dtypes(exclude=np.number).columns))

        st.divider()

        st.subheader("Column Health")
        st.dataframe(profile["details"], use_container_width=True,
                     hide_index=True)

        st.subheader("Numeric Summary")
        if not profile["numeric_summary"].empty:
            st.dataframe(profile["numeric_summary"].round(2),
                         use_container_width=True)

        st.subheader("Dataset Preview")
        st.dataframe(df.head(100), use_container_width=True)


# =====================================================
# CLEAN DATA
# =====================================================

elif page == "Clean Data":

    page_heading(
        "Data Cleaning Studio",
        "Prepare your dataset for accurate analysis."
    )

    df = st.session_state.raw_df

    if df is None:
        st.warning("Load a dataset first.")

    else:
        strategy = st.selectbox(
            "Missing value strategy",
            ["median/mode", "mean", "zero"]
        )

        dup = st.checkbox("Remove duplicate rows", True)
        trim = st.checkbox("Trim text whitespace", True)
        headers = st.checkbox("Standardize column names", True)

        if st.button("Run Data Cleaning", type="primary"):
            try:
                cleaned, summary = clean_dataset(
                    df, strategy, dup, trim, headers
                )
                st.session_state.clean_df = cleaned
                st.session_state.clean_summary = summary
                st.success("Cleaning completed!")
            except Exception as e:
                st.error(str(e))

        if st.session_state.clean_summary:
            s = st.session_state.clean_summary

            a, b, c = st.columns(3)
            a.metric("Rows Before", s["rows_before"])
            b.metric("Rows After", s["rows_after"])
            c.metric("Missing After", s["missing_after"])

            st.subheader("Cleaning Actions")
            for action in s["actions"]:
                st.write("✓", action)

            st.dataframe(
                st.session_state.clean_df.head(100),
                use_container_width=True
            )

            st.download_button(
                "Download Cleaned CSV",
                st.session_state.clean_df.to_csv(index=False).encode("utf-8"),
                "DashStand_cleaned.csv",
                "text/csv"
            )


# =====================================================
# EXPLORE & DASHBOARD
# =====================================================

elif page == "Explore & Dashboard":

    page_heading(
        "Interactive Analytics",
        "Explore metrics, trends and relationships in your data."
    )

    df = require_data()

    if df is not None:

        profile = profile_dataset(df)
        spec = infer_kpis(df)
        numeric = spec["numeric"]
        cats = spec["categorical"]

        a, b, c, d = st.columns(4)
        a.metric("Records", f"{len(df):,}")
        b.metric("Fields", len(df.columns))
        c.metric("Quality", f"{profile['quality_score']}/100")
        d.metric("Duplicates", f"{profile['duplicates']:,}")

        if numeric:
            st.subheader("Numeric Metric Explorer")

            metric = st.selectbox("Select Numeric Column", numeric)

            x, y, z = st.columns(3)
            x.metric("Total", f"{df[metric].sum():,.2f}")
            y.metric("Average", f"{df[metric].mean():,.2f}")
            z.metric("Median", f"{df[metric].median():,.2f}")

            fig = px.histogram(
                df, x=metric, marginal="box",
                title=f"Distribution of {metric}"
            )
            st.plotly_chart(plot_style(fig), use_container_width=True)

        if cats and numeric:
            st.subheader("Category Performance")

            col1, col2 = st.columns(2)
            with col1:
                cat = st.selectbox("Category", cats)
            with col2:
                val = st.selectbox("Numeric Metric", numeric,
                                   key="explore_metric")

            agg = (
                df.groupby(cat, dropna=False)[val]
                .sum().reset_index()
                .sort_values(val, ascending=False).head(20)
            )

            fig = px.bar(agg, x=cat, y=val, title=f"{val} by {cat}")
            st.plotly_chart(plot_style(fig), use_container_width=True)

        if len(numeric) >= 2:
            fig = px.imshow(
                df[numeric].corr(), text_auto=".2f",
                title="Correlation Heatmap", aspect="auto"
            )
            st.plotly_chart(plot_style(fig), use_container_width=True)

        st.subheader("Automated Findings")
        for item in generate_insights(df):
            st.write("•", item)

        st.dataframe(df.head(100), use_container_width=True)


# =====================================================
# ASK YOUR DATA
# =====================================================

elif page == "Ask Your Data":

    page_heading(
        "Ask Your Data",
        "Ask questions about your dataset in simple language."
    )

    df = require_data()

    if df is not None:

        st.markdown("""
        <div class="info-card">
            <h4>Try asking questions</h4>
            What is the total sales? · What is the average price? ·
            Which value is highest?
        </div>
        """, unsafe_allow_html=True)

        q = st.text_input(
            "Your question",
            placeholder="Example: What is the total sales?"
        )

        if st.button("Analyze Question", type="primary") and q:
            try:
                st.info(answer_question(df, q))
            except Exception as e:
                st.error(str(e))

        st.caption(
            "Uses rule-based question matching, not a general-purpose AI engine."
        )


# =====================================================
# INSIGHTS & RECOMMENDATIONS
# =====================================================

elif page == "Insights & Recommendations":

    page_heading(
        "Insights & Recommendations",
        "Discover patterns and identify areas for analyst review."
    )

    df = require_data()

    if df is not None:

        profile = profile_dataset(df)
        findings = generate_insights(df)

        a, b = st.columns(2)
        a.metric("Data Quality", f"{profile['quality_score']}/100")
        b.metric("Insights Generated", len(findings))

        st.subheader("Detected Insights")
        for i, finding in enumerate(findings, 1):
            st.markdown(f"**{i}.** {finding}")

        st.divider()
        st.subheader("Recommended Analyst Checks")

        recommendations = []

        if profile["missing"]:
            recommendations.append(
                "Review missing values and confirm the selected treatment."
            )

        if profile["duplicates"]:
            recommendations.append(
                "Inspect duplicate records before removing them."
            )

        if not df.select_dtypes(include=np.number).empty:
            recommendations.append(
                "Investigate unusually high or low numeric values."
            )

        if any(not pd.api.types.is_numeric_dtype(df[c]) for c in df.columns):
            recommendations.append(
                "Check category names for spelling and whitespace differences."
            )

        if not recommendations:
            recommendations.append(
                "Validate business definitions with domain knowledge."
            )

        for item in recommendations:
            st.write("•", item)

        st.caption("Recommendations are rule-based suggestions.")


# =====================================================
# SQL EXPLORER
# =====================================================

elif page == "SQL Explorer":

    page_heading(
        "SQL Explorer",
        "Explore your uploaded dataset using SQL queries."
    )

    df = require_data()

    if df is not None:

        st.info("Active dataset is available as uploaded_data.")

        query = st.text_area(
            "Write SQL Query",
            "SELECT * FROM uploaded_data LIMIT 10;",
            height=140
        )

        if st.button("Execute SQL", type="primary"):
            try:
                result = run_sql(df, query)
                st.success(f"Query returned {len(result):,} rows.")
                st.dataframe(result, use_container_width=True)
            except Exception as e:
                st.error(str(e))


# =====================================================
# WHAT-IF SIMULATOR
# =====================================================

elif page == "What-if Simulator":

    page_heading(
        "What-if Simulator",
        "Test how percentage changes affect numeric metrics."
    )

    df = require_data()

    if df is not None:

        numeric = list(df.select_dtypes(include=np.number).columns)

        if not numeric:
            st.warning("No numeric columns found.")

        else:
            col = st.selectbox("Select Numeric Column", numeric)
            pct = st.slider("Change Percentage", -50, 100, 10, 5)

            before, after, changed = what_if(df, col, pct)

            a, b, c = st.columns(3)
            a.metric("Original Total", f"{before:,.2f}")
            b.metric("Scenario Total", f"{after:,.2f}")
            c.metric("Difference", f"{after-before:,.2f}", f"{pct}%")

            st.subheader("Scenario Dataset")
            st.dataframe(changed.head(50), use_container_width=True)

            st.caption("This is a sensitivity scenario, not a forecast.")


# =====================================================
# REPORT CENTER
# =====================================================

elif page == "Report Center":

    page_heading(
        "Report Center",
        "Download your data and analytical findings."
    )

    df = require_data()

    if df is not None:

        profile = profile_dataset(df)
        insights = generate_insights(df)

        st.subheader("Download Reports")

        st.download_button(
            "Download CSV Data",
            df.to_csv(index=False).encode("utf-8"),
            "DashStand_data.csv",
            "text/csv",
            use_container_width=True
        )

        st.download_button(
            "Download Excel Analysis Report",
            excel_report(df, profile, insights),
            "DashStand_analysis.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

        st.download_button(
            "Download PDF Summary",
            pdf_report(df, profile, insights),
            "DashStand_summary.pdf",
            "application/pdf",
            use_container_width=True
        )

        st.divider()
        st.subheader("Report Findings")

        for item in insights:
            st.write("•", item)


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    ✦ Crafted by <span style="color:#60c9ff;font-weight:800">
    Pratiksha Sakre</span>
</div>
""", unsafe_allow_html=True)
