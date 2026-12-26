-- Do customers come back?
-- customer_unique_id is the person; customer_id is new for every order, so it can't be used here.
WITH per_customer AS (
    SELECT c.customer_unique_id,
           COUNT(DISTINCT o.order_id) AS orders,
           SUM(i.price) AS spend
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT CASE WHEN orders = 1 THEN '1 order' ELSE '2 or more orders' END AS customer_type,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct,
       ROUND(SUM(spend), 2) AS revenue,
       ROUND(100.0 * SUM(spend) / SUM(SUM(spend)) OVER (), 2) AS revenue_share_pct,
       ROUND(AVG(spend), 2) AS avg_spend_per_customer
FROM per_customer
GROUP BY customer_type
ORDER BY customer_type;
