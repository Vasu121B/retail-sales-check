import pandas as pd
import pytest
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
