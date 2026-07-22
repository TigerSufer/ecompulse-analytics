-- 案例 10：2026-02-14 CTR 异常维度贡献
-- 基线：异常日前 7 天同维度的平均 CTR
WITH params AS (
    SELECT '2026-02-14' AS anomaly_date
), daily_dim AS (
    SELECT
        event_date,
        channel,
        device,
        category,
        COUNT(*) AS impressions,
        SUM(clicked) AS clicks
    FROM dwd_impression_detail
    GROUP BY event_date, channel, device, category
), current_day AS (
    SELECT d.*
    FROM daily_dim d, params p
    WHERE d.event_date = p.anomaly_date
), baseline AS (
    SELECT
        d.channel,
        d.device,
        d.category,
        AVG(d.impressions) AS baseline_impressions,
        AVG(d.clicks) AS baseline_clicks,
        1.0 * SUM(d.clicks) / NULLIF(SUM(d.impressions), 0) AS baseline_ctr
    FROM daily_dim d, params p
    WHERE d.event_date >= date(p.anomaly_date, '-7 day')
      AND d.event_date < p.anomaly_date
    GROUP BY d.channel, d.device, d.category
), contribution AS (
    SELECT
        c.channel,
        c.device,
        c.category,
        c.impressions AS current_impressions,
        c.clicks AS current_clicks,
        ROUND(1.0 * c.clicks / NULLIF(c.impressions, 0), 6) AS current_ctr,
        ROUND(b.baseline_ctr, 6) AS baseline_ctr,
        ROUND(c.clicks - c.impressions * b.baseline_ctr, 2) AS click_gap
    FROM current_day c
    JOIN baseline b
      USING (channel, device, category)
)
SELECT
    *,
    ROUND(
        CASE WHEN click_gap < 0 THEN -click_gap ELSE 0 END /
        NULLIF(SUM(CASE WHEN click_gap < 0 THEN -click_gap ELSE 0 END) OVER (), 0),
        4
    ) AS negative_gap_contribution
FROM contribution
ORDER BY click_gap ASC;
