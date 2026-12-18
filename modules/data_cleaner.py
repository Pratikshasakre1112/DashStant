import pandas as pd
import numpy as np

def clean_dataset(df, missing_strategy="median/mode", remove_duplicates=True,
                  trim_text=True, standardize_headers=True):
    cleaned = df.copy()
    actions = []
    before_rows, before_cols = cleaned.shape

    if standardize_headers:
        new_cols = []
        for c in cleaned.columns:
            s = str(c).strip().lower()
            s = "_".join(s.replace("-", " ").replace("/", " ").split())
            new_cols.append(s or "unnamed_column")
        # Keep names unique.
        seen = {}
        unique_cols = []
        for c in new_cols:
            seen[c] = seen.get(c, 0) + 1
            unique_cols.append(c if seen[c] == 1 else f"{c}_{seen[c]}")
        if list(cleaned.columns) != unique_cols:
            cleaned.columns = unique_cols
            actions.append("Standardized column names.")

    if trim_text:
        obj_cols = cleaned.select_dtypes(include=["object", "string"]).columns
        for col in obj_cols:
            cleaned[col] = cleaned[col].map(lambda x: x.strip() if isinstance(x, str) else x)
        if len(obj_cols):
            actions.append(f"Trimmed whitespace in {len(obj_cols)} text column(s).")

    if remove_duplicates:
        dupes = int(cleaned.duplicated().sum())
        if dupes:
            cleaned = cleaned.drop_duplicates().copy()
            actions.append(f"Removed {dupes:,} duplicate row(s).")
        else:
            actions.append("No duplicate rows found.")

    missing_before = int(cleaned.isna().sum().sum())
    if missing_before:
        for col in cleaned.columns:
            if not cleaned[col].isna().any():
                continue
            if pd.api.types.is_numeric_dtype(cleaned[col]):
                if missing_strategy == "zero":
                    fill_value = 0
                elif missing_strategy == "mean":
                    fill_value = cleaned[col].mean()
                else:
                    fill_value = cleaned[col].median()
                cleaned[col] = cleaned[col].fillna(fill_value)
            else:
                mode = cleaned[col].mode(dropna=True)
                fill_value = mode.iloc[0] if not mode.empty else "Unknown"
                cleaned[col] = cleaned[col].fillna(fill_value)
        actions.append(f"Filled {missing_before:,} missing cell(s) using {missing_strategy} for numeric columns and mode/Unknown for text.")
    else:
        actions.append("No missing values found.")

    # Conservative type inference: only convert object columns when conversion is highly successful.
    for col in cleaned.select_dtypes(include=["object"]).columns:
        converted = pd.to_numeric(cleaned[col], errors="coerce")
        nonempty = cleaned[col].notna().sum()
        if nonempty and converted.notna().sum() / nonempty >= 0.9:
            cleaned[col] = converted
            actions.append(f"Converted '{col}' to numeric.")
    summary = {
        "rows_before": before_rows, "rows_after": len(cleaned),
        "columns_before": before_cols, "columns_after": len(cleaned.columns),
        "missing_before": missing_before,
        "missing_after": int(cleaned.isna().sum().sum()),
        "duplicates_removed": before_rows - len(cleaned) if remove_duplicates else 0,
        "actions": actions
    }
    return cleaned, summary
