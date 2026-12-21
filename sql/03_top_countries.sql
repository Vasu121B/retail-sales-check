-- Question: which countries brought in the most revenue?
SELECT Country,
       COUNT(DISTINCT InvoiceNo) AS invoices,
       ROUND(SUM(revenue), 2) AS revenue
FROM sales
GROUP BY Country
ORDER BY revenue DESC;
