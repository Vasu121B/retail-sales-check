# Retail sales check

Personal project. Which months and products brought in the most
money for an online gift shop, and how much was cancelled?

November 2011 was the biggest month, about £1.50 million, likely
Christmas buying. Repeat customers matter even more: 2,845 customers
with 2+ invoices brought in 93.1% of the revenue from customers we
can identify.

Data is the [UCI Online Retail set](https://archive.ics.uci.edu/dataset/352/online+retail)
(Chen, 2015, CC BY 4.0): 541,909 invoice lines, Dec 2010 to Dec
2011. Public data, not employer data. One row is one invoice line.
December 2011 is a part month. Many rows have no customer ID, so repeat numbers cover known customers only.

`analyze.py` removes 5,268 duplicate lines, then keeps sales lines
only (not cancelled, quantity and price above zero). That left
524,878 lines, and the counts add up: raw = duplicates + non-sales
+ clean. Clean rows go into SQLite. Queries in `sql/` total revenue
by month (CTE + LAG for change from the month before), product,
country, and repeat against one-time customers. The SQL monthly
total is checked against the Python total, £10,642,110.80.

The top product was the Regency Cakestand 3 Tier (£174,157). Most
revenue, 84.6%, came from the United Kingdom. Cancelled lines: about £894,000.

Limit: revenue, not profit. The file has no costs.

Run it (23 MB workbook goes in `data/` first, from UCI page):

```
pip install -r requirements.txt
python3 analyze.py
python3 -m pytest tests/
```

Charts and CSVs land in `output/`.
