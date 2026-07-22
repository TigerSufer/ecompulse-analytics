-- 案例 02：7 日滚动经营指标
-- 注意：滚动 CTR/CVR 应使用滚动分子 ÷ 滚动分母，而不是日率简单平均
SELECT
    event_date,
    SUM(net_gmv) OVER w AS net_gmv_7d,
    SUM(impressions) OVER w AS impressions_7d,
    SUM(clicks) OVER w AS clicks_7d,
    SUM(paid_orders) OVER w AS paid_orders_7d,
    ROUND(
        1.0 * SUM(clicks) OVER w /
        NULLIF(SUM(impressions) OVER w, 0), 6
    ) AS ctr_7d,
    ROUND(
        1.0 * SUM(paid_orders) OVER w /
        NULLIF(SUM(clicks) OVER w, 0), 6
    ) AS click_cvr_7d,
    ROUND(AVG(net_gmv) OVER w, 2) AS avg_daily_net_gmv_7d
FROM dws_daily_kpi
WINDOW w AS (
    ORDER BY event_date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
)
ORDER BY event_date;
