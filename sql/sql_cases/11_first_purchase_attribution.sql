-- 案例 11：首次支付订单的末次曝光归因
WITH paid_orders AS (
    SELECT
        o.*,
        ROW_NUMBER() OVER (
            PARTITION BY o.user_id
            ORDER BY o.order_time, o.order_id
        ) AS purchase_rank
    FROM raw_orders o
    WHERE o.net_gmv > 0
), first_purchase AS (
    SELECT *
    FROM paid_orders
    WHERE purchase_rank = 1
)
SELECT
    i.channel,
    i.device,
    i.category,
    COUNT(*) AS first_buyers,
    ROUND(SUM(f.net_gmv), 2) AS first_purchase_net_gmv,
    ROUND(AVG(f.net_gmv), 2) AS first_purchase_aov,
    ROUND(1.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS first_buyer_share
FROM first_purchase f
JOIN raw_impressions i
  ON f.impression_id = i.impression_id
GROUP BY i.channel, i.device, i.category
ORDER BY first_purchase_net_gmv DESC;
