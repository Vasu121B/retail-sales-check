import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from analyze import clean

def row(**kw):
    base = dict(InvoiceNo="100", StockCode="12345", Description="MUG",
                Quantity=2, InvoiceDate="2011-01-05", UnitPrice=3.0,
                CustomerID=1, Country="United Kingdom")
    base.update(kw); return base

def test_clean_keeps_sale_and_counts_problems():
    df = pd.DataFrame([row(), row(), row(InvoiceNo="C101", Quantity=-1),
                       row(InvoiceNo="102", Quantity=0), row(InvoiceNo="103", CustomerID=None)])
    sales, counts = clean(df)
    assert counts["raw_rows"] == 5
    assert counts["duplicate_rows_removed"] == 1
    assert counts["cancelled_rows"] == 1
    assert len(sales) == 2
    assert sales["revenue"].sum() == 12.0

def test_month_is_year_month():
    sales, _ = clean(pd.DataFrame([row()]))
    assert sales.iloc[0]["month"] == "2011-01"


def test_cancelled_value_is_positive_amount():
    _, counts = clean(pd.DataFrame([row(), row(InvoiceNo="C101", Quantity=-2)]))
    assert counts["cancelled_value"] == 6.0


def test_missing_column_is_named():
    with pytest.raises(ValueError, match="Country"):
        clean(pd.DataFrame([row()]).drop(columns=["Country"]))

def test_repeat_customer_query(tmp_path):
    import sqlite3
    from analyze import save_sqlite, run_sql, BASE
    sales, _ = clean(pd.DataFrame([
        row(InvoiceNo="1", CustomerID=1), row(InvoiceNo="2", CustomerID=1),
        row(InvoiceNo="3", CustomerID=2), row(InvoiceNo="4", CustomerID=None)]))
    db = tmp_path / "r.db"; save_sqlite(sales, db)
    out = run_sql(db, BASE / "sql" / "04_repeat_customers.sql")
    repeat = out[out.customer_type.str.startswith("Repeat")].iloc[0]
    assert repeat.customers == 1 and repeat.invoices == 2
