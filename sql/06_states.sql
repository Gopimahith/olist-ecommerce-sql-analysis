-- Where are the customers, and where are freight and lateness a problem?
WITH order_totals AS (
    SELECT order_id, SUM(price) AS revenue, SUM(freight_value) AS freight
    FROM order_items
    GROUP BY order_id
)
SELECT c.customer_state AS state,
       COUNT(*) AS orders,
       ROUND(SUM(t.revenue), 2) AS revenue,
       ROUND(100.0 * SUM(t.revenue) / SUM(SUM(t.revenue)) OVER (), 2) AS revenue_share_pct,
       ROUND(100.0 * SUM(t.freight) / SUM(t.revenue), 1) AS freight_pct_of_revenue,
       ROUND(100.0 * AVG(date(o.order_delivered_customer_date)
                       > date(o.order_estimated_delivery_date)), 1) AS late_delivery_pct
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_totals t ON t.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY state
ORDER BY SUM(t.revenue) DESC;
