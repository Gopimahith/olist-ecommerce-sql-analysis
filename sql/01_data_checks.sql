-- Can the data be trusted before any analysis?
-- Compares what was sold (price + freight) with what customers paid, for delivered orders.
WITH sold AS (
    SELECT SUM(i.price + i.freight_value) AS amount
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'delivered'
),
paid AS (
    SELECT SUM(p.payment_value) AS amount
    FROM order_payments p
    JOIN orders o ON o.order_id = p.order_id
    WHERE o.order_status = 'delivered'
)
SELECT 'All orders' AS check_name, COUNT(*) AS value FROM orders
UNION ALL SELECT 'Delivered orders', COUNT(*) FROM orders WHERE order_status = 'delivered'
UNION ALL SELECT 'Repeated order ids', COUNT(*) - COUNT(DISTINCT order_id) FROM orders
UNION ALL SELECT 'Delivered orders with no delivery date', COUNT(*)
          FROM orders WHERE order_status = 'delivered' AND order_delivered_customer_date IS NULL
UNION ALL SELECT 'Products with no category', COUNT(*) FROM products WHERE product_category_name IS NULL
UNION ALL SELECT 'Orders with more than one review', COUNT(*)
          FROM (SELECT order_id FROM order_reviews GROUP BY order_id HAVING COUNT(*) > 1)
UNION ALL SELECT 'Sold value incl. freight (BRL)', ROUND(amount, 2) FROM sold
UNION ALL SELECT 'Paid value (BRL)', ROUND(amount, 2) FROM paid
UNION ALL SELECT 'Difference (% of sold)', ROUND(100.0 * (sold.amount - paid.amount) / sold.amount, 3) FROM sold, paid;
