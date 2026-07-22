-- 案例 12：会话级转化表现
WITH session_level AS (
    SELECT
        session_id,
        user_id,
        channel,
        device,
        MIN(event_time) AS session_start,
        COUNT(*) AS impressions,
        MAX(clicked) AS has_click,
        MAX(added_cart) AS has_add_cart,
        MAX(ordered) AS has_order,
        MAX(paid) AS has_pay,
        SUM(net_gmv) AS net_gmv
    FROM dwd_impression_detail
    GROUP BY session_id, user_id, channel, device
)
SELECT
    channel,
    device,
    COUNT(*) AS sessions,
    ROUND(AVG(impressions), 2) AS avg_impressions_per_session,
    ROUND(AVG(has_click), 4) AS session_click_rate,
    ROUND(AVG(has_add_cart), 4) AS session_cart_rate,
    ROUND(AVG(has_pay), 4) AS session_pay_rate,
    ROUND(SUM(net_gmv), 2) AS net_gmv,
    ROUND(SUM(net_gmv) / NULLIF(COUNT(*), 0), 2) AS gmv_per_session
FROM session_level
GROUP BY channel, device
ORDER BY gmv_per_session DESC;
