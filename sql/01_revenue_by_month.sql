SELECT month,
       COUNT(*) AS lines,
       COUNT(DISTINCT InvoiceNo) AS invoices,
       ROUND(SUM(revenue), 2) AS revenue
FROM sales
GROUP BY month
ORDER BY month;
