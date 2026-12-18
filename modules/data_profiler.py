import pandas as pd
import numpy as np

def profile_dataset(df):
    rows, cols = df.shape
    total_cells = max(rows * cols, 1)
    missing = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())
    completeness = 100 * (1 - missing / total_cells)
    uniqueness = 100 * (1 - duplicates / max(rows, 1))
    score = round(max(0, min(100, 0.75 * completeness + 0.25 * uniqueness)), 1)
    details = pd.DataFrame({
        "column": df.columns.astype(str),
        "dtype": [str(x) for x in df.dtypes],
        "missing": [int(x) for x in df.isna().sum()],
        "missing_%": [round(100*x/max(rows,1), 2) for x in df.isna().sum()],
        "unique_values": [int(df[c].nunique(dropna=True)) for c in df.columns],
    })
    numeric = df.select_dtypes(include=np.number)
    return {
        "rows": rows, "columns": cols, "missing": missing,
        "duplicates": duplicates, "quality_score": score,
        "details": details,
        "numeric_summary": numeric.describe().T if len(numeric.columns) else pd.DataFrame()
    }
