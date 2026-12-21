# Retail sales check

A year of invoice lines from an online gift shop. I wanted to know which months actually brought the money in, and how much of it came back as cancellations.

![Revenue by month](images/revenue_by_month.svg)

November 2011 was the biggest month at £1,503,866.78, which looks like Christmas buying starting early. The other number that stood out: 2,845 customers who ordered more than once account for 93.1% of the revenue from customers I can identify. Plenty of rows have no customer ID, so that share only covers known customers.

The top product was the Regency Cakestand 3 Tier (£174,156.54). The United Kingdom made up 84.6% of revenue. Cancelled lines came to about £894,000, so roughly 8 pence in every pound ordered never stuck.

## Cleaning, because the raw file needs it

Data: [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) (Chen, 2015, CC BY 4.0), 541,909 invoice lines from Dec 2010 to Dec 2011. Public data, not employer data. One row is one invoice line, and December 2011 is only a part month.

`analyze.py` drops 5,268 exact duplicates, then keeps sales lines only: not cancelled, quantity and price above zero. That leaves 524,878 lines, and the split adds back up (raw = duplicates + non-sales + clean), which the script checks. Clean rows go into SQLite. The SQL in `sql/` totals revenue by month (a CTE with `LAG` for the change from the month before), product, country, and repeat versus one-time customers. The SQL monthly total is checked against the Python total: £10,642,110.80 both ways.

This is revenue, not profit. The file has no costs, so I cannot say what the shop actually earned. The same summary tables also feed my [Excel dashboard](https://github.com/Vasu121B/retail-excel-dashboard).

## Run it

Download the workbook from the UCI page into `data/`, then:

```
pip install -r requirements.txt
python3 analyze.py
python3 -m pytest tests/
```

Charts and CSVs land in `output/`.
