-- ===== DATA QUALITY CHECKS =====
SELECT 'duplicate_order_ids' AS check_name, COUNT(*)-COUNT(DISTINCT order_id) AS issues FROM orders
UNION ALL SELECT 'orders_without_items', COUNT(*) FROM orders o WHERE NOT EXISTS (SELECT 1 FROM order_items i WHERE i.order_id=o.order_id)
UNION ALL SELECT 'items_without_order', COUNT(*) FROM order_items i WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.order_id=i.order_id)
UNION ALL SELECT 'delivered_missing_delivery_date', COUNT(*) FROM orders WHERE order_status='delivered' AND order_delivered_customer_date IS NULL
UNION ALL SELECT 'delivered_before_purchase', COUNT(*) FROM orders WHERE order_delivered_customer_date < order_purchase_timestamp
UNION ALL SELECT 'products_missing_category', COUNT(*) FROM products WHERE product_category_name IS NULL OR product_category_name=''
UNION ALL SELECT 'non_positive_price', COUNT(*) FROM order_items WHERE price<=0
UNION ALL SELECT 'orders_with_multiple_reviews', COUNT(*) FROM (SELECT order_id FROM reviews GROUP BY order_id HAVING COUNT(*)>1);

-- ===== MODEL =====
-- Business rules: analysis window = full months Jan 2017 - Aug 2018 (2016 is sparse, Sep-Oct 2018 incomplete);
-- revenue = item price (GMV, excl. freight); only 'delivered' orders count as revenue.
DROP VIEW IF EXISTS v_order_review; DROP VIEW IF EXISTS v_orders; DROP VIEW IF EXISTS v_items;
CREATE VIEW v_order_review AS SELECT order_id, ROUND(AVG(review_score),2) AS review_score FROM reviews GROUP BY order_id;

CREATE VIEW v_orders AS
SELECT o.order_id, o.customer_id, c.customer_unique_id, c.customer_state, c.customer_city,
       substr(o.order_purchase_timestamp,1,7) AS ym, substr(o.order_purchase_timestamp,1,4) AS yr,
       date(o.order_purchase_timestamp) AS purchase_date,
       ROUND(julianday(o.order_delivered_customer_date)-julianday(o.order_purchase_timestamp),1) AS delivery_days,
       ROUND(julianday(o.order_delivered_customer_date)-julianday(o.order_estimated_delivery_date),1) AS days_vs_estimate,
       CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END AS is_late,
       r.review_score,
       (SELECT ROUND(SUM(price),2) FROM order_items i WHERE i.order_id=o.order_id) AS items_value,
       (SELECT ROUND(SUM(freight_value),2) FROM order_items i WHERE i.order_id=o.order_id) AS freight_value,
       (SELECT payment_type FROM payments p WHERE p.order_id=o.order_id ORDER BY payment_value DESC LIMIT 1) AS main_payment_type
FROM orders o JOIN customers c ON c.customer_id=o.customer_id
LEFT JOIN v_order_review r ON r.order_id=o.order_id
WHERE o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL
  AND substr(o.order_purchase_timestamp,1,7) BETWEEN '2017-01' AND '2018-08';

CREATE VIEW v_items AS
SELECT i.order_id, i.product_id, i.seller_id, i.price, i.freight_value,
       COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       s.seller_state, vo.ym, vo.yr, vo.customer_state, vo.customer_unique_id, vo.review_score, vo.is_late
FROM order_items i JOIN v_orders vo ON vo.order_id=i.order_id
LEFT JOIN products p ON p.product_id=i.product_id
LEFT JOIN category_translation t ON t.product_category_name=p.product_category_name
LEFT JOIN sellers s ON s.seller_id=i.seller_id;
