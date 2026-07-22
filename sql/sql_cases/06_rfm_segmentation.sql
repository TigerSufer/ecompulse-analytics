-- 案例 06：RFM 用户分层
WITH anchor AS (
    SELECT date(MAX(order_date), '+1 day') AS snapshot_date
    FROM raw_orders
), rfm_base AS (
    SELECT
        o.user_id,
        CAST(julianday(a.snapshot_date) - julianday(MAX(o.order_date)) AS INTEGER) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(o.net_gmv), 2) AS monetary
    FROM raw_orders o
    CROSS JOIN anchor a
    GROUP BY o.user_id
), scored AS (
    SELECT
        *,
        6 - NTILE(5) OVER (ORDER BY recency_days ASC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
)
SELECT
    *,
    r_score + f_score + m_score AS rfm_total,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'high_value'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'at_risk'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'new_potential'
        ELSE 'regular'
    END AS rfm_segment
FROM scored
ORDER BY rfm_total DESC, monetary DESC;
