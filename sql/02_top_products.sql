-- Question: which products brought in the most revenue?
-- Product codes start with a digit. This leaves out postage and manual lines.
SELECT StockCode,
       Description,
       SUM(Quantity) AS units,
       ROUND(SUM(revenue), 2) AS revenue
FROM sales
WHERE StockCode GLOB '[0-9]*'
GROUP BY StockCode, Description
ORDER BY revenue DESC
LIMIT 10;
