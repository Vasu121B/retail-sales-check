-- Question: how much revenue came in each month, and how did it
-- change from the month before?
WITH monthly AS (
    SELECT month,
           COUNT(*) AS lines,
           COUNT(DISTINCT InvoiceNo) AS invoices,
           ROUND(SUM(revenue), 2) AS revenue
    FROM sales
    GROUP BY month
)
SELECT month, lines, invoices, revenue,
       ROUND(revenue - LAG(revenue) OVER (ORDER BY month), 2)
           AS change_from_last_month
FROM monthly
ORDER BY month;
