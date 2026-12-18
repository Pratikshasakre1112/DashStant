import sqlite3
import pandas as pd
import re

def run_sql(df, query):
    # A fresh in-memory database is used for each query; only SELECT is allowed.
    if not re.match(r"^\s*(select|with)\b", query, flags=re.I):
        raise ValueError("Only SELECT queries are allowed in this read-only explorer.")
    conn = sqlite3.connect(":memory:")
    try:
        df.to_sql("uploaded_data", conn, index=False, if_exists="replace")
        return pd.read_sql_query(query, conn)
    finally:
        conn.close()
