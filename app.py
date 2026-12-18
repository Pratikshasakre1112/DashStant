
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

from modules.data_loader import load_dataset
from modules.data_cleaner import clean_dataset
from modules.data_profiler import profile_dataset
from modules.analytics_engine import (
    infer_kpis, generate_insights, answer_question, what_if
)
from modules.sql_engine import run_sql
from modules.report_generator import excel_report, pdf_report


st.set_page_config(
    page_title="DashStand" | Analytics Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- PROFESSIONAL UI ----------------

st.markdown("""
<style>
.stApp {
    background: #0b1120;
    color: #e5e7eb;
}

[data-testid="stHeader"] {
    background: rgba(11,17,32,0.95);
}

[data-testid="stSidebar"] {
    background: #111c32;
    border-right: 1px solid #263754;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

.hero {
    background: linear-gradient(120deg,#172554,#1d4ed8,#6d28d9);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
    border: 1px solid #3b82f6;
}

.hero h1 {
    color: white;
    font-size: 38px;
    font-weight: 800;
    margin-bottom: 5px;
}

.hero p {
    color: #dbeafe;
    font-size: 15px;
}

h1, h2, h3, h4, p, label {
    color: #e5e7eb;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#17243b,#1e3150);
    border: 1px solid #334b70;
    padding: 20px;
    border-radius: 15px;
}

[data-testid="stMetricLabel"] {
    color: #93c5fd !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 28px;
    font-weight: 800;
}

[data-testid="stMetricDelta"] {
    color: #86efac !important;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg,#2563eb,#7c3aed);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 9px 18px;
    font-weight: 700;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border: 1px solid #93c5fd;
    color: white;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
.stTextInput input,
.stTextArea textarea {
    background: #17243b;
    color: white;
    border-color: #334b70;
}

[data-testid="stDataFrame"] {
    border: 1px solid #334b70;
    border-radius: 12px;
}

hr {
    border-color: #334b70;
}

.sidebar-brand {
    background: linear-gradient(120deg,#1d4ed8,#6d28d9);
    padding: 18px;
    border-radius: 14px;
    margin-bottom: 20px;
}

.sidebar-brand h2 {
    color: white;
    margin: 0;
}

.sidebar-brand p {
    color: #dbeafe;
    font-size: 12px;
    margin: 5px 0 0 0;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "raw_df" not in st.session_state:
    st.session_state.raw_df = None

if "clean_df" not in st.session_state:
    st.session_state.clean_df = None

if "clean_summary" not in st.session_state:
    st.session_state.clean_summary = None


# ---------------- HELPER FUNCTIONS ----------------

def current_df():
    if st.session_state.clean_df is not None:
        return st.session_state.clean_df
    return st.session_state.raw_df


def require_data():
    df = current_df()
    if df is None:
        st.warning("Please upload a dataset or load a sample dataset first.")
        return None
    return df


def page_heading(title, subtitle):
    st.markdown(f"""
    <div class="hero">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <h2>📊 DashStant</h2>
        <p>ZERO-SETUP ANALYTICS STUDIO</p>
    </div>
    """, unsafe_allow_html=True)

    st.caption("WORKSPACE NAVIGATION")

    pages = [
        "Overview",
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
        "Navigate",
        pages,
        label_visibility="collapsed"
    )

    st.divider()

    if current_df() is not None:
        st.success("Dataset loaded")
        st.caption(f"{len(current_df()):,} records available")
    else:
        st.info("No dataset loaded")

    if st.button("Reset Workspace", use_container_width=True):
        st.session_state.raw_df = None
        st.session_state.clean_df = None
        st.session_state.clean_summary = None
        st.rerun()

    st.divider()
    st.caption("Built with Python · Pandas · Streamlit")


# ---------------- OVERVIEW ----------------

if page == "Overview":

    page_heading(
        "DashStant Analytics Studio",
        "Transform raw data into meaningful business insights."
    )

    st.subheader("Your Analytics Workspace")

    c1, c2, c3 = st.columns(3)

    c1.metric("Input Formats", "CSV + Excel")
    c2.metric("Analytics Engine", "Python Rules")
    c3.metric("Setup Required", "Minimal")

    st.divider()

    st.subheader("Start with a Sample Dataset")

    samples = {
        "Retail Sales": "sample_sales.csv",
        "Customer Analysis": "sample_customers.csv",
        "Inventory": "sample_inventory.xlsx"
    }

    choice = st.selectbox("Select sample dataset", list(samples))

    if st.button("Load Sample Dataset", type="primary"):

        path = Path("data") / samples[choice]

        try:
            if path.suffix == ".xlsx":
                df = pd.read_excel(path)
            else:
                df = pd.read_csv(path)

            st.session_state.raw_df = df
            st.session_state.clean_df = None
            st.session_state.clean_summary = None

            st.success(f"{choice} loaded successfully!")

        except Exception as e:
            st.error(f"Unable to load sample: {e}")

    st.divider()

    st.subheader("How DashStant Works")

    a, b, c = st.columns(3)

    a.markdown("### 01. Upload")
    a.write("Import your CSV or Excel data.")

    b.markdown("### 02. Analyze")
    b.write("Clean, explore and discover patterns.")

    c.markdown("### 03. Report")
    c.write("Generate reports and business insights.")

    st.info(
        "DashStant uses Python-based rules and statistics. "
        "It does not require an AI API."
    )


# ---------------- UPLOAD & DATA HEALTH ----------------

elif page == "Upload & Data Health":

    page_heading(
        "Data Health Center",
        "Upload, inspect and understand your dataset."
    )

    uploaded = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded:

        try:
            df = load_dataset(uploaded)

            st.session_state.raw_df = df
            st.session_state.clean_df = None
            st.session_state.clean_summary = None

            st.success(f"{uploaded.name} uploaded successfully!")

        except Exception as e:
            st.error(str(e))

    df = st.session_state.raw_df

    if df is not None:

        profile = profile_dataset(df)

        a, b, c, d = st.columns(4)

        a.metric("Total Rows", f"{profile['rows']:,}")
        b.metric("Total Columns", f"{profile['columns']:,}")
        c.metric("Missing Cells", f"{profile['missing']:,}")
        d.metric("Quality Score", f"{profile['quality_score']}/100")

        st.divider()

        st.subheader("Column Health")
        st.dataframe(
            profile["details"],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Numeric Summary")

        if not profile["numeric_summary"].empty:
            st.dataframe(
                profile["numeric_summary"].round(2),
                use_container_width=True
            )

        st.subheader("Dataset Preview")
        st.dataframe(df.head(100), use_container_width=True)


# ---------------- CLEAN DATA ----------------

elif page == "Clean Data":

    page_heading(
        "Data Cleaning Studio",
        "Prepare your data for accurate analysis."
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

                st.success("Data cleaning completed!")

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

            st.subheader("Cleaned Dataset")

            st.dataframe(
                st.session_state.clean_df.head(100),
                use_container_width=True
            )

            st.download_button(
                "Download Cleaned CSV",
                st.session_state.clean_df.to_csv(index=False).encode("utf-8"),
                "dashstant_cleaned.csv",
                "text/csv"
            )


# ---------------- EXPLORE & DASHBOARD ----------------

elif page == "Explore & Dashboard":

    page_heading(
        "Interactive Analytics Dashboard",
        "Explore your business data through metrics and visualizations."
    )

    df = require_data()

    if df is not None:

        profile = profile_dataset(df)
        insights = generate_insights(df)
        spec = infer_kpis(df)

        a, b, c, d = st.columns(4)

        a.metric("Total Records", f"{len(df):,}")
        b.metric("Total Fields", len(df.columns))
        c.metric("Data Quality", f"{profile['quality_score']}/100")
        d.metric("Duplicates", f"{profile['duplicates']:,}")

        numeric = spec["numeric"]
        cats = spec["categorical"]

        st.divider()

        if numeric:

            st.subheader("Numeric Metric Explorer")

            metric = st.selectbox(
                "Select Numeric Column",
                numeric
            )

            x, y, z = st.columns(3)

            x.metric("Total", f"{df[metric].sum():,.2f}")
            y.metric("Average", f"{df[metric].mean():,.2f}")
            z.metric("Median", f"{df[metric].median():,.2f}")

            fig = px.histogram(
                df,
                x=metric,
                title=f"Distribution of {metric}",
                marginal="box",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        if cats and numeric:

            st.subheader("Category Performance")

            col1, col2 = st.columns(2)

            with col1:
                cat = st.selectbox("Select Category", cats)

            with col2:
                val = st.selectbox(
                    "Select Numeric Metric",
                    numeric,
                    key="dashboard_metric"
                )

            agg = (
                df.groupby(cat, dropna=False)[val]
                .sum()
                .reset_index()
                .sort_values(val, ascending=False)
                .head(20)
            )

            fig = px.bar(
                agg,
                x=cat,
                y=val,
                title=f"{val} by {cat}",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        if len(numeric) >= 2:

            st.subheader("Correlation Analysis")

            fig = px.imshow(
                df[numeric].corr(),
                text_auto=".2f",
                aspect="auto",
                title="Numeric Correlation Heatmap",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Automated Findings")

        for item in insights:
            st.write("•", item)

        st.subheader("Dataset Preview")
        st.dataframe(df.head(100), use_container_width=True)


# ---------------- ASK YOUR DATA ----------------

elif page == "Ask Your Data":

    page_heading(
        "Ask Your Data",
        "Ask simple questions and get answers from your dataset."
    )

    df = require_data()

    if df is not None:

        st.write(
            "Ask about totals, averages, highest values, "
            "lowest values or dataset size."
        )

        q = st.text_input(
            "Enter your question",
            placeholder="Example: What is the total sales?"
        )

        if st.button("Analyze Question", type="primary") and q:

            try:
                st.info(answer_question(df, q))
            except Exception as e:
                st.error(str(e))

        st.caption(
            "This version uses rule-based question matching, "
            "not a general-purpose AI or NLP engine."
        )


# ---------------- INSIGHTS ----------------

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
            st.write(f"**{i}.** {finding}")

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

        if any(
            not pd.api.types.is_numeric_dtype(df[c])
            for c in df.columns
        ):
            recommendations.append(
                "Check category names for spelling and whitespace differences."
            )

        if not recommendations:
            recommendations.append(
                "Validate business definitions and compare findings with domain knowledge."
            )

        for item in recommendations:
            st.write("•", item)

        st.caption(
            "Recommendations are rule-based suggestions for analyst review."
        )


# ---------------- SQL EXPLORER ----------------

elif page == "SQL Explorer":

    page_heading(
        "SQL Explorer",
        "Run SELECT queries on your uploaded dataset."
    )

    df = require_data()

    if df is not None:

        st.info(
            "Active dataset is available as a temporary SQLite table: uploaded_data"
        )

        query = st.text_area(
            "Write SQL Query",
            "SELECT * FROM uploaded_data LIMIT 10;",
            height=130
        )

        if st.button("Execute SQL", type="primary"):

            try:

                result = run_sql(df, query)

                st.success(
                    f"Query returned {len(result):,} row(s)."
                )

                st.dataframe(result, use_container_width=True)

            except Exception as e:
                st.error(str(e))


# ---------------- WHAT IF SIMULATOR ----------------

elif page == "What-if Simulator":

    page_heading(
        "What-if Simulator",
        "Explore how a percentage change affects a numeric metric."
    )

    df = require_data()

    if df is not None:

        numeric = list(
            df.select_dtypes(include=np.number).columns
        )

        if not numeric:

            st.warning("No numeric columns found.")

        else:

            col = st.selectbox(
                "Select Numeric Column",
                numeric
            )

            pct = st.slider(
                "Change Percentage",
                -50, 100, 10, 5
            )

            before, after, changed = what_if(df, col, pct)

            a, b, c = st.columns(3)

            a.metric("Original Total", f"{before:,.2f}")
            b.metric("Scenario Total", f"{after:,.2f}")
            c.metric(
                "Difference",
                f"{after-before:,.2f}",
                f"{pct}%"
            )

            st.subheader("Scenario Dataset")

            st.dataframe(
                changed.head(50),
                use_container_width=True
            )

            st.caption(
                "This is a simple sensitivity scenario, not a forecast."
            )


# ---------------- REPORT CENTER ----------------

elif page == "Report Center":

    page_heading(
        "Report Center",
        "Export your data and analytical findings."
    )

    df = require_data()

    if df is not None:

        profile = profile_dataset(df)
        insights = generate_insights(df)

        st.subheader("Download Reports")

        st.download_button(
            "Download CSV Data",
            df.to_csv(index=False).encode("utf-8"),
            "dashstant_data.csv",
            "text/csv",
            use_container_width=True
        )

        st.download_button(
            "Download Excel Analysis Report",
            excel_report(df, profile, insights),
            "dashstant_analysis.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

        st.download_button(
            "Download PDF Summary",
            pdf_report(df, profile, insights),
            "dashstant_summary.pdf",
            "application/pdf",
            use_container_width=True
        )

        st.divider()

        st.subheader("Report Findings")

        for item in insights:
            st.write("•", item)
# ---------------- FOOTER ----------------

st.markdown("""
<div style="
    text-align: center;
    padding: 25px 10px 10px 10px;
    margin-top: 40px;
    border-top: 1px solid #334b70;
">
    <p style="
        color: #94a3b8;
        font-size: 13px;
        margin: 0;
        letter-spacing: 0.5px;
    ">
        ✦ Crafted by <span style="color: #60a5fa; font-weight: 700;">
        Pratiksha Sakre</span>
    </p>
</div>
""", unsafe_allow_html=True)