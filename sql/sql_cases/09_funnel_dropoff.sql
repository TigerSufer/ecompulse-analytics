-- 案例 09：全周期事件漏斗和环节流失
WITH totals AS (
    SELECT
        COUNT(*) AS impressions,
        SUM(played) AS plays,
        SUM(clicked) AS clicks,
        SUM(added_cart) AS add_carts,
        SUM(ordered) AS orders,
        SUM(paid) AS paid_orders
    FROM dwd_impression_detail
), funnel AS (
    SELECT 1 AS stage_order, 'impression' AS stage, impressions AS events FROM totals
    UNION ALL SELECT 2, 'play', plays FROM totals
    UNION ALL SELECT 3, 'click', clicks FROM totals
    UNION ALL SELECT 4, 'add_cart', add_carts FROM totals
    UNION ALL SELECT 5, 'order', orders FROM totals
    UNION ALL SELECT 6, 'pay', paid_orders FROM totals
), with_previous AS (
    SELECT
        *,
        LAG(events) OVER (ORDER BY stage_order) AS previous_events,
        FIRST_VALUE(events) OVER (ORDER BY stage_order) AS first_stage_events
    FROM funnel
)
SELECT
    stage_order,
    stage,
    events,
    previous_events - events AS step_dropoff,
    ROUND(1.0 * events / NULLIF(previous_events, 0), 4) AS step_conversion,
    ROUND(1.0 * events / NULLIF(first_stage_events, 0), 4) AS overall_conversion
FROM with_previous
ORDER BY stage_order;
