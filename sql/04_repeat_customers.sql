-- Question: do repeat customers bring in more than one-time buyers?
-- Rows with no customer ID are left out, so this covers known customers only.
WITH per_customer AS (
    SELECT CustomerID,
           COUNT(DISTINCT InvoiceNo) AS invoices,
           SUM(revenue) AS revenue
    FROM sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
)
SELECT CASE WHEN invoices > 1 THEN 'Repeat (2+ invoices)'
            ELSE 'One invoice' END AS customer_type,
       COUNT(*) AS customers,
       SUM(invoices) AS invoices,
       ROUND(SUM(revenue), 2) AS revenue
FROM per_customer
GROUP BY customer_type
ORDER BY revenue DESC;
