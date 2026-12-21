# Retail sales check

A year of invoice lines from an online gift shop. Which months brought the money in, and how much came back as cancellations?

![Revenue by month](images/revenue_by_month.svg)

November 2011 was the biggest month, £1,503,866.78, which looks like Christmas buying starting early. Repeat customers (2,845) are 93.1% of revenue from identifiable customers. Many rows have no customer ID, so known customers only.

Top product: Regency Cakestand 3 Tier, £174,156.54. The UK made up 84.6% of revenue. Cancelled lines came to about £894,000.

## Cleaning, because the raw file needs it

Data: [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) (Chen, 2015, CC BY 4.0), 541,909 invoice lines, Dec 2010 to Dec 2011. Public data, not employer data. One row is one invoice line; December 2011 is a part month.

`analyze.py` drops 5,268 duplicates, keeps sales lines only (not cancelled, quantity and price above zero), leaving 524,878. Raw = duplicates + non-sales + clean, checked in the script. Clean rows go to SQLite; `sql/` totals revenue by month (CTE, `LAG` for monthly change), product, country, repeat versus one-time. SQL total against Python: £10,642,110.80 both ways.

Revenue, not profit: the file has no costs. The same tables feed my [Excel dashboard](https://github.com/Vasu121B/retail-excel-dashboard).

## Run it

Download the workbook from the UCI page into `data/`, then:

```
pip install -r requirements.txt
python3 analyze.py
python3 -m pytest tests/
```


