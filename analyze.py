"""Retail sales check.

Question: which months and products brought in the most money, and how
much was cancelled?

Reads the UCI Online Retail workbook, cleans it, loads the clean rows
into SQLite, runs the SQL in sql/, and writes charts + a summary.
"""
import json
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
RAW = BASE / "data" / "Online Retail.xlsx"
OUT = BASE / "output"


def load_raw(path=RAW):
    return pd.read_excel(path, dtype={"InvoiceNo": str, "StockCode": str})


REQUIRED = ["InvoiceNo", "StockCode", "Description", "Quantity",
            "InvoiceDate", "UnitPrice", "CustomerID", "Country"]


def clean(df):
    """Return (clean_df, counts dict). Rules are kept simple on purpose."""
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")
    counts = {"raw_rows": int(len(df))}
    df = df.copy()
    df["InvoiceNo"] = df["InvoiceNo"].astype("string").str.strip()
    df["Description"] = df["Description"].astype("string").str.strip()
    counts["missing_customer"] = int(df["CustomerID"].isna().sum())
    counts["missing_description"] = int(df["Description"].isna().sum())
    before = len(df)
    df = df.drop_duplicates()
    counts["duplicate_rows_removed"] = int(before - len(df))
    # Count cancellations after de-duplication so the counts reconcile:
    # raw = duplicates removed + rows that are not sales + clean rows.
    df["is_cancelled"] = df["InvoiceNo"].str.startswith("C", na=False)
    counts["cancelled_rows"] = int(df["is_cancelled"].sum())
    # Sales rows only for revenue: not cancelled, quantity and price above 0.
    sales = df[(~df["is_cancelled"]) & (df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
    counts["rows_not_sales"] = int(len(df) - len(sales))
    sales["revenue"] = sales["Quantity"] * sales["UnitPrice"]
    sales["InvoiceDate"] = pd.to_datetime(sales["InvoiceDate"])
    sales["month"] = sales["InvoiceDate"].dt.to_period("M").astype(str)
    counts["clean_rows"] = int(len(sales))
    if counts["raw_rows"] != (counts["duplicate_rows_removed"]
                                  + counts["rows_not_sales"] + counts["clean_rows"]):
        raise ValueError("row counts do not reconcile")
    cancelled = df[df["is_cancelled"]].copy()
    # Cancelled quantities are negative, so report the value as a
    # positive amount of money that did not stay as sales.
    counts["cancelled_value"] = round(abs(float((cancelled["Quantity"] * cancelled["UnitPrice"]).sum())), 2)
    return sales, counts


def save_sqlite(sales, db_path):
    cols = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
            "UnitPrice", "CustomerID", "Country", "revenue", "month"]
    with sqlite3.connect(db_path) as con:
        sales[cols].assign(InvoiceDate=sales["InvoiceDate"].astype(str)).to_sql(
            "sales", con, if_exists="replace", index=False)


def run_sql(db_path, sql_file):
    with sqlite3.connect(db_path) as con:
        return pd.read_sql(Path(sql_file).read_text(), con)


def charts(monthly, top_products):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(monthly["month"], monthly["revenue"] / 1000)
    ax.set_ylabel("Revenue (£000s)")
    ax.set_title("Revenue by month (Nov 2011 highest; Dec 2011 is a part month)")
    best = monthly.loc[monthly["revenue"].idxmax()]
    ax.annotate(f"{best['month']}", (best["month"], best["revenue"] / 1000),
                textcoords="offset points", xytext=(0, 6), ha="center")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(OUT / "revenue_by_month.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    top = top_products.iloc[::-1]
    ax.barh(top["Description"].fillna(top["StockCode"]), top["revenue"] / 1000)
    ax.set_xlabel("Revenue (£000s)")
    ax.set_title("Top 10 products by revenue")
    fig.tight_layout()
    fig.savefig(OUT / "top_products.png", dpi=150)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    sales, counts = clean(load_raw())
    db = OUT / "retail.db"
    save_sqlite(sales, db)
    monthly = run_sql(db, BASE / "sql" / "01_revenue_by_month.sql")
    top_products = run_sql(db, BASE / "sql" / "02_top_products.sql")
    top_countries = run_sql(db, BASE / "sql" / "03_top_countries.sql")
    repeat = run_sql(db, BASE / "sql" / "04_repeat_customers.sql")
    # Check: SQL monthly total must match the pandas clean total.
    if abs(monthly["revenue"].sum() - sales["revenue"].sum()) >= 0.01:
        raise ValueError("SQL monthly total does not match Python total")
    monthly.to_csv(OUT / "revenue_by_month.csv", index=False)
    top_products.to_csv(OUT / "top_products.csv", index=False)
    top_countries.to_csv(OUT / "top_countries.csv", index=False)
    repeat.to_csv(OUT / "repeat_customers.csv", index=False)
    charts(monthly, top_products)

    best_month = monthly.loc[monthly["revenue"].idxmax()]
    uk_share = float(top_countries.loc[top_countries["Country"] == "United Kingdom", "revenue"].sum()
                     / top_countries["revenue"].sum() * 100)
    summary = {
        **counts,
        "total_revenue_gbp": round(float(sales["revenue"].sum()), 2),
        "best_month": str(best_month["month"]),
        "best_month_revenue_gbp": round(float(best_month["revenue"]), 2),
        "top_product": str(top_products.iloc[0]["Description"]),
        "top_product_revenue_gbp": round(float(top_products.iloc[0]["revenue"]), 2),
        "uk_share_percent": round(uk_share, 1),
        "countries": int(sales["Country"].nunique()),
        "known_customer_revenue_gbp": round(float(repeat["revenue"].sum()), 2),
        "repeat_customers": int(repeat.loc[repeat["customer_type"].str.startswith("Repeat"), "customers"].sum()),
        "repeat_revenue_share_of_known_percent": round(float(
            repeat.loc[repeat["customer_type"].str.startswith("Repeat"), "revenue"].sum()
            / repeat["revenue"].sum() * 100), 1),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
