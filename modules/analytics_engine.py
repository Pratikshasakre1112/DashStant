import pandas as pd
import numpy as np

def infer_kpis(df):
    numeric = list(df.select_dtypes(include=np.number).columns)
    date_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    cat_cols = [c for c in df.columns if c not in numeric and c not in date_cols]
    kpis = []
    for col in numeric[:8]:
        s = df[col].dropna()
        if len(s):
            kpis.append({"name": f"Total {col}", "value": float(s.sum()), "kind": "sum", "column": col})
            kpis.append({"name": f"Average {col}", "value": float(s.mean()), "kind": "mean", "column": col})
    return {"numeric": numeric, "categorical": cat_cols, "dates": date_cols, "kpis": kpis}

def generate_insights(df):
    insights = []
    if df.empty:
        return ["The dataset has no rows to analyze."]
    missing = df.isna().sum()
    if missing.sum():
        col = str(missing.idxmax())
        insights.append(f"'{col}' has the most missing values ({int(missing.max())}). Review this field before relying on it.")
    else:
        insights.append("The dataset has no missing cells.")
    dupes = int(df.duplicated().sum())
    insights.append(f"{dupes:,} duplicate row(s) detected." if dupes else "No exact duplicate rows detected.")
    numeric = df.select_dtypes(include=np.number)
    if len(numeric.columns):
        variances = numeric.nunique().sort_values(ascending=False)
        top = variances.index[0]
        insights.append(f"'{top}' has the widest variety of numeric values ({int(variances.iloc[0])} distinct values).")
        for col in numeric.columns:
            s = numeric[col].dropna()
            if len(s) >= 5 and s.std() > 0:
                z = ((s - s.mean()) / s.std()).abs()
                count = int((z > 3).sum())
                if count:
                    insights.append(f"'{col}' contains {count} potential outlier(s) beyond 3 standard deviations.")
                    break
        if len(numeric.columns) >= 2:
            corr = numeric.corr(numeric_only=True)
            pairs = []
            for i, a in enumerate(corr.columns):
                for b in corr.columns[i+1:]:
                    v = corr.loc[a,b]
                    if pd.notna(v):
                        pairs.append((abs(float(v)), float(v), a, b))
            if pairs:
                _, v, a, b = max(pairs)
                strength = "strong" if abs(v) >= .7 else "moderate" if abs(v) >= .4 else "weak"
                insights.append(f"'{a}' and '{b}' have a {strength} {('positive' if v > 0 else 'negative')} correlation (r={v:.2f}); this is association, not proof of causation.")
    cat = [c for c in df.columns if c not in numeric.columns]
    for col in cat[:1]:
        counts = df[col].astype(str).value_counts()
        if len(counts):
            insights.append(f"Most common '{col}' value is '{counts.index[0]}' ({int(counts.iloc[0])} rows).")
    return insights[:8]

def answer_question(df, question):
    q = question.lower()
    numeric = list(df.select_dtypes(include=np.number).columns)
    matched = [c for c in df.columns if str(c).lower() in q]
    col = matched[0] if matched else None
    if col and pd.api.types.is_numeric_dtype(df[col]):
        s = df[col].dropna()
        if any(w in q for w in ["average", "mean", "avg"]):
            return f"Average {col}: {s.mean():,.2f} (based on {len(s):,} non-missing values)."
        if any(w in q for w in ["highest", "maximum", "max", "largest"]):
            idx = df[col].idxmax()
            return f"Highest {col}: {df.loc[idx, col]:,.2f}" + (f" in row {idx}." )
        if any(w in q for w in ["lowest", "minimum", "min", "smallest"]):
            idx = df[col].idxmin()
            return f"Lowest {col}: {df.loc[idx, col]:,.2f} in row {idx}."
        if any(w in q for w in ["total", "sum"]):
            return f"Total {col}: {s.sum():,.2f}."
        return f"'{col}' summary: total {s.sum():,.2f}, average {s.mean():,.2f}, minimum {s.min():,.2f}, maximum {s.max():,.2f}."
    if numeric and any(w in q for w in ["summary", "describe", "statistics", "stats"]):
        return df[numeric].describe().round(2).to_string()
    if any(w in q for w in ["rows", "records", "size", "how many"]):
        return f"The dataset contains {len(df):,} rows and {len(df.columns):,} columns."
    return "I couldn't confidently map that question to a calculation. Try: 'total sales', 'average profit', 'highest revenue', or 'how many rows?'"

def what_if(df, column, percent_change):
    result = df.copy()
    if column not in result.columns or not pd.api.types.is_numeric_dtype(result[column]):
        raise ValueError("Choose a numeric column.")
    original = result[column].sum()
    result[column] = result[column] * (1 + percent_change / 100)
    return original, result[column].sum(), result
