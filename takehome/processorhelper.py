import pandas as pd
from fuzzywuzzy import process
import os
import uuid
import json
from pathlib import Path
import shutil

UPLOAD_DIR = Path("uploads")
RESULTS_DIR = Path("results")
UPLOAD_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

# -------------------------
# 1. Dynamic Target Column Mapping
# -------------------------
def generate_variants(base_name):
    """
    Generate common variants for a canonical column name.
    """
    variants = [base_name, base_name.title(), base_name.upper()]
    synonyms = {
        "revenue": ["sales", "amount", "total"],
        "revenue_type": ["rev type", "rev_category", "revenue_category"],
        "product": ["product", "prod", "bundle"],
        "product_mix": ["product mix", "prod mix", "mix"],
        "customer": ["client", "customer code", "acct"],
        "year": ["fiscal_year", "yr"],
        "month": ["period_month", "mnth"]
    }
    if base_name in synonyms:
        variants += synonyms[base_name]
    return variants

base_columns = ["year", "month", "customer", "revenue", "revenue_type", "product", "product_mix"]
target_cols = {col: generate_variants(col) for col in base_columns}


# -------------------------
# 2. Fuzzy Column Mapping + Disambiguation
# -------------------------
def map_columns_fuzzy(df_cols, target_cols, threshold=80):
    mapped = {}
    for std_name, variants in target_cols.items():
        best_match = None
        best_score = 0
        for col in df_cols:
            score = max([process.extractOne(col, [v])[1] for v in variants])
            if score >= threshold and score > best_score:
                best_match = col
                best_score = score
        if best_match:
            mapped[best_match] = std_name
    return mapped

def resolve_column(df_cols, user_input):
    normalized_cols = [c.lower().replace(" ", "_") for c in df_cols]
    user_col = user_input.lower().replace(" ", "_")

    # Exact match
    if user_col in normalized_cols:
        return df_cols[normalized_cols.index(user_col)]

    # Fuzzy match
    matches = process.extract(user_input, df_cols, limit=3)
    if len(matches) > 1 and matches[0][1] - matches[1][1] < 10:
        print(f"Multiple columns match '{user_input}'. Please select one:")
        for i, (col, score) in enumerate(matches):
            print(f"{i+1}. {col} (score={score})")
        choice = int(input("Select column number: ")) - 1
        return matches[choice][0]

    if matches[0][1] >= 80:
        return matches[0][0]

    raise ValueError(f"Column '{user_input}' not found or ambiguous.")


# -------------------------
# 3. Schema Inference
# -------------------------
def infer_schema(df: pd.DataFrame, target_cols: dict):
    mapped_cols = map_columns_fuzzy(df.columns, target_cols)
    df = df.rename(columns=mapped_cols)

    schema = {"time": [], "dimension": [], "metric": []}
    for col in df.columns:
        if col.lower() in ["year", "month"]:
            schema["time"].append(col)
        elif pd.api.types.is_numeric_dtype(df[col]):
            schema["metric"].append(col)
        else:
            schema["dimension"].append(col)
    return df, schema


# -------------------------
# 4. Normalization
# -------------------------
def normalize_data(df: pd.DataFrame, schema: dict) -> pd.DataFrame:
    if "year" in schema["time"] and "month" in schema["time"]:
        df["period"] = pd.to_datetime(
            df["year"].astype(str) + "-" + df["month"].astype(str) + "-01"
        ).dt.to_period("Q").astype(str)
    elif "year" in schema["time"]:
        df["period"] = df["year"].astype(str)
    else:
        df["period"] = "Unknown"
    return df


# -------------------------
# 5. Concentration Analysis
# -------------------------
def concentration_analysis(df: pd.DataFrame, group_by_col: str, agg_col: str):
    results = {}
    for period, g in df.groupby("period"):
        grouped = g.groupby(group_by_col)[agg_col].sum().sort_values(ascending=False)
        total = grouped.sum()
        if total == 0:
            continue
        cum_share = grouped.cumsum() / total
        results[period] = {
            "top_10%_count": (cum_share <= 0.1).sum() + 1,
            "top_20%_count": (cum_share <= 0.2).sum() + 1,
            "top_50%_count": (cum_share <= 0.5).sum() + 1,
        }
    return pd.DataFrame(results)


# -------------------------
# 6. AI Insights
# -------------------------
def detect_anomalies(concentration_df: pd.DataFrame):
    anomalies = []
    for metric in concentration_df.index:
        series = concentration_df.loc[metric]
        mean, std = series.mean(), series.std()
        for period, val in series.items():
            if std > 0 and abs((val - mean) / std) > 2:
                anomalies.append(
                    f"[ANOMALY] {period}: {metric}={val} deviates significantly (μ={mean:.2f}, σ={std:.2f})."
                )
    return anomalies


def ai_narrative(concentration_df: pd.DataFrame) -> list[str]:
    narratives = []
    for period in concentration_df.columns:
        top10 = concentration_df.loc["top_10%_count", period]
        if top10 <= 2:
            narratives.append(
                f"In {period}, revenue is highly concentrated: the top 10% of revenue comes from just {top10} customers."
            )
        elif top10 > 10:
            narratives.append(
                f"In {period}, revenue is broadly distributed: the top 10% of revenue spans {top10} customers."
            )
        else:
            narratives.append(
                f"In {period}, revenue concentration is moderate: {top10} customers account for the top 10% of revenue."
            )
    return narratives


def ai_insights(concentration_df: pd.DataFrame) -> dict:
    insights = []
    for period in concentration_df.columns:
        top10 = concentration_df.loc["top_10%_count", period]
        if top10 <= 2:
            insights.append(f"[RED] {period}: Extremely high concentration risk (top 10% = {top10} customers).")
        elif top10 > 10:
            insights.append(f"[GREEN] {period}: Healthy diversification (top 10% = {top10} customers).")
        else:
            insights.append(f"[YELLOW] {period}: Moderate concentration (top 10% = {top10} customers).")

    anomalies = detect_anomalies(concentration_df)
    narratives = ai_narrative(concentration_df)

    return {
        "flags": insights,
        "anomalies": anomalies,
        "narratives": narratives
    }

def read_file(file_path):
    file_path_str = str(file_path)
    if file_path_str.endswith((".xlsx", ".xls")):
        return pd.read_excel(file_path_str)
    return pd.read_csv(file_path_str)


def process_file(file_path: Path, group_by: str, agg_col: str, result_file: str) -> str:
    # 1. Infer schema & normalize
    try:
        df = read_file(file_path)
        df, schema = infer_schema(df, target_cols)
        df = normalize_data(df, schema)

        # 2. Resolve columns
        user_group = "product"
        user_agg = "revenue"
        group_col = resolve_column(df.columns, user_group)
        agg_col = resolve_column(df.columns, user_agg)

        # 3. Run analysis
        concentration_df = concentration_analysis(df, group_by_col=group_col, agg_col=agg_col)

        # 4. AI insights
        insights = ai_insights(concentration_df)
        
        result_json = {
            "columns": concentration_df.index.tolist(),
            "table": concentration_df.reset_index().to_dict(orient="records"),
            "insights": insights["flags"]
        }
        
        # 5. Save results
        with open(result_file, "w") as f:
            json.dump(result_json, f, indent=2)

    except Exception as e:
        error_file = file_path.parent / f"{result_file}_error.json"
        with open(error_file, "w") as f:
            json.dump({"error": str(e)}, f, indent=2)
