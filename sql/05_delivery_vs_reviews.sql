-- Does late delivery go together with bad reviews?
-- Some orders have several reviews, so only the latest one is used.
WITH latest_review AS (
    SELECT order_id, review_score
    FROM (
        SELECT order_id, review_score,
               ROW_NUMBER() OVER (PARTITION BY order_id
                                  ORDER BY review_answer_timestamp DESC, review_id) AS rn
        FROM order_reviews
    )
    WHERE rn = 1
),
delivered AS (
    SELECT order_id,
           julianday(date(order_delivered_customer_date))
         - julianday(date(order_estimated_delivery_date)) AS days_late
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
)
SELECT CASE WHEN days_late <= 0 THEN '1. On time or early'
            WHEN days_late <= 3 THEN '2. 1-3 days late'
            WHEN days_late <= 7 THEN '3. 4-7 days late'
            ELSE '4. More than 7 days late' END AS delivery,
       COUNT(*) AS reviewed_orders,
       ROUND(AVG(r.review_score), 2) AS avg_review_score,
       ROUND(100.0 * AVG(r.review_score <= 2), 1) AS bad_review_pct
FROM delivered d
JOIN latest_review r ON r.order_id = d.order_id
GROUP BY delivery
ORDER BY delivery;
