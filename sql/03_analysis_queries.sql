-- Q1. Headline KPIs
SELECT COUNT(*) AS orders, COUNT(DISTINCT customer_unique_id) AS customers, ROUND(SUM(items_value),0) AS revenue,
       ROUND(SUM(items_value)/COUNT(*),1) AS aov, ROUND(100.0*SUM(freight_value)/SUM(items_value),1) AS freight_pct_of_revenue,
       ROUND(AVG(review_score),2) AS avg_review, ROUND(AVG(delivery_days),1) AS avg_delivery_days, ROUND(100.0*AVG(is_late),1) AS late_pct
FROM v_orders;

-- Q2. Monthly revenue, orders and MoM growth
WITH m AS (SELECT ym, COUNT(*) orders, SUM(items_value) revenue FROM v_orders GROUP BY ym)
SELECT ym, orders, ROUND(revenue,0) revenue, ROUND(revenue/orders,1) aov,
       ROUND(100.0*(revenue-LAG(revenue) OVER (ORDER BY ym))/LAG(revenue) OVER (ORDER BY ym),1) AS mom_growth_pct
FROM m ORDER BY ym;

-- Q3. Top 10 categories by revenue with share and avg review
SELECT category, COUNT(DISTINCT order_id) orders, ROUND(SUM(price),0) revenue,
       ROUND(100.0*SUM(price)/(SELECT SUM(price) FROM v_items),1) share_pct, ROUND(AVG(review_score),2) avg_review
FROM v_items GROUP BY category ORDER BY revenue DESC LIMIT 10;

-- Q4. Revenue and delivery performance by customer state (top 10)
SELECT customer_state, COUNT(*) orders, ROUND(SUM(items_value),0) revenue, ROUND(AVG(delivery_days),1) avg_delivery_days,
       ROUND(100.0*AVG(is_late),1) late_pct, ROUND(AVG(review_score),2) avg_review,
       ROUND(100.0*SUM(freight_value)/SUM(items_value),1) freight_pct
FROM v_orders GROUP BY customer_state ORDER BY revenue DESC LIMIT 10;

-- Q5. Delivery performance vs review score (core business question)
SELECT CASE WHEN days_vs_estimate<=0 THEN '1. On time / early' WHEN days_vs_estimate<=3 THEN '2. Late 1-3 days'
            WHEN days_vs_estimate<=7 THEN '3. Late 4-7 days' ELSE '4. Late 8+ days' END AS delivery_bucket,
       COUNT(*) orders, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM v_orders WHERE review_score IS NOT NULL),1) pct_orders,
       ROUND(AVG(review_score),2) avg_review, ROUND(100.0*AVG(review_score<=2),1) pct_bad_reviews
FROM v_orders WHERE review_score IS NOT NULL GROUP BY 1 ORDER BY 1;

-- Q6. Repeat purchase rate (by unique customer)
WITH c AS (SELECT customer_unique_id, COUNT(*) n FROM v_orders GROUP BY 1)
SELECT COUNT(*) customers, SUM(n>1) repeat_customers, ROUND(100.0*SUM(n>1)/COUNT(*),1) repeat_pct FROM c;

-- Q7. Does a late first order reduce repeat purchase?
WITH ranked AS (SELECT customer_unique_id, is_late, review_score, ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY purchase_date, order_id) rn,
                       COUNT(*) OVER (PARTITION BY customer_unique_id) n FROM v_orders)
SELECT CASE WHEN is_late=1 THEN 'First order late' ELSE 'First order on time' END AS first_order,
       COUNT(*) customers, ROUND(100.0*AVG(n>1),2) repeat_pct FROM ranked WHERE rn=1 GROUP BY 1;

-- Q8. Payment method mix and AOV
SELECT main_payment_type, COUNT(*) orders, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM v_orders),1) share_pct,
       ROUND(SUM(items_value)/COUNT(*),1) aov FROM v_orders GROUP BY 1 ORDER BY orders DESC;

-- Q9. Seller concentration (Pareto: share of revenue from top 20% of sellers)
WITH s AS (SELECT seller_id, SUM(price) rev FROM v_items GROUP BY seller_id),
r AS (SELECT rev, NTILE(5) OVER (ORDER BY rev DESC) q FROM s)
SELECT q AS seller_quintile, COUNT(*) sellers, ROUND(SUM(rev),0) revenue, ROUND(100.0*SUM(rev)/(SELECT SUM(rev) FROM s),1) share_pct FROM r GROUP BY q ORDER BY q;

-- Q10. Worst-performing categories on reviews (min 500 orders), with late share
SELECT category, COUNT(DISTINCT order_id) orders, ROUND(AVG(review_score),2) avg_review, ROUND(100.0*AVG(is_late),1) late_pct, ROUND(SUM(price),0) revenue
FROM v_items GROUP BY category HAVING COUNT(DISTINCT order_id)>=500 ORDER BY avg_review LIMIT 8;

-- Q11. RFM-style segmentation (reference date = end of analysis window)
WITH r AS (SELECT customer_unique_id, julianday('2018-08-31')-julianday(MAX(purchase_date)) recency, COUNT(*) freq, SUM(items_value) mon FROM v_orders GROUP BY 1),
s AS (SELECT *, NTILE(4) OVER (ORDER BY recency DESC) r_s, NTILE(4) OVER (ORDER BY mon) m_s FROM r)
SELECT CASE WHEN freq>=2 AND r_s>=3 THEN 'Active repeat buyers' WHEN freq>=2 THEN 'Lapsed repeat buyers'
            WHEN m_s=4 AND r_s>=3 THEN 'Recent high-value one-timers' WHEN r_s>=3 THEN 'Recent one-timers' ELSE 'Dormant one-timers' END AS segment,
       COUNT(*) customers, ROUND(SUM(mon),0) revenue, ROUND(100.0*SUM(mon)/(SELECT SUM(mon) FROM r),1) revenue_share_pct
FROM s GROUP BY 1 ORDER BY revenue DESC;
