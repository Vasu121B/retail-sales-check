# Retail sales check

Personal project. I wanted to see which months and products brought in
the most money for an online gift shop, and how much was cancelled.

Data is the [UCI Online Retail set](https://archive.ics.uci.edu/dataset/352/online+retail)
(Chen, 2015, CC BY 4.0): 541,909
invoice lines from Dec 2010 to Dec 2011. It is public data, not from
an employer. December 2011 is only a part month in the file.

`analyze.py` removes duplicate lines, then keeps sales lines only:
not cancelled, quantity above zero, price above zero. That left
524,878 lines. Cancelled lines came to about £894,000. A lot of rows
have no customer ID, so I did not use customer ID for the totals.

Clean rows go into SQLite. The queries in `sql/` do the monthly,
product, and country totals. November 2011 was the biggest month at
about £1.50 million. The top product was the Regency Cakestand 3 Tier.
Most revenue, 84.6%, was from the United Kingdom.

Running `analyze.py` also makes two charts in `output/`:
revenue by month and top products. The chart images are generated
files, so they are not kept in this repo.

Run it:

```
pip install -r requirements.txt
python3 analyze.py
python3 -m pytest tests/
```

One limit: this shows revenue, not profit, because the file has no costs.

The workbook goes in `data/` first. It is not in this repo because it
is 23 MB. Download it from the UCI page linked above.
