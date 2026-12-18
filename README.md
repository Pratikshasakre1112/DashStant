
# 📊 DashStant – Zero-Setup Analytics Studio

### Transform Raw Data into Meaningful Business Insights.

DashStant is an interactive Data Analytics platform that helps users upload, clean, explore, analyze, and visualize datasets without complicated setup.

## 🚀 Features

- **Data Upload:** Import CSV and Excel files.
- **Data Health Center:** Check missing values, duplicates, columns, and data quality.
- **Data Cleaning:** Handle missing values, remove duplicates, and standardize columns.
- **Interactive Dashboard:** Explore KPIs, charts, distributions, and correlations.
- **Ask Your Data:** Get answers to basic questions using rule-based analysis.
- **Insights & Recommendations:** Discover patterns and suggested analyst checks.
- **SQL Explorer:** Execute SELECT queries on uploaded datasets.
- **What-if Simulator:** Explore percentage-based changes in numeric metrics.
- **Report Center:** Download CSV, Excel, and PDF reports.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Interactive web application |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Plotly | Interactive visualizations |
| SQLite | SQL query execution |
| OpenPyXL | Excel support |
| XlsxWriter | Excel report generation |
| ReportLab | PDF reports |

## 📂 Project Structure

```text
DashStand/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── sample_sales.csv
│   ├── sample_customers.csv
│   └── sample_inventory.xlsx
│
└── modules/
    ├── data_loader.py
    ├── data_cleaner.py
    ├── data_profiler.py
    ├── analytics_engine.py
    ├── sql_engine.py
    └── report_generator.py
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd DashStand
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

## 📊 How DashStant Works

1. Upload a CSV or Excel dataset.
2. Inspect data quality.
3. Clean and prepare the dataset.
4. Explore interactive visualizations.
5. Ask questions and discover insights.
6. Run SQL queries and what-if scenarios.
7. Download analytical reports.

## 📝 Project Notes

- Uses Python-based rules and statistical calculations.
- Does not require an AI API key.
- Ask Your Data uses basic rule-based question matching.
- What-if analysis is a sensitivity scenario, not a forecasting model.
- Data quality score is a heuristic measure.

## 👩‍💻 Created By

**Pratiksha Sakre**

✦ Crafted with passion for Data Analytics.

---

⭐ If you find this project interesting, consider giving it a star!