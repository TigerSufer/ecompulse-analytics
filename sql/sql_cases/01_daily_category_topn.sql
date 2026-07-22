-- 案例 01：每日净 GMV Top 3 品类
-- 能力点：聚合、ROW_NUMBER、分区排名
WITH category_daily AS (
    SELECT
        event_date,
        category,
        COUNT(*) AS impressions,
        SUM(clicked) AS clicks,
        SUM(paid) AS paid_orders,
        ROUND(SUM(net_gmv), 2) AS net_gmv
    FROM dwd_impression_detail
    GROUP BY event_date, category
), ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY event_date
            ORDER BY net_gmv DESC, paid_orders DESC, category
        ) AS gmv_rank
    FROM category_daily
)
SELECT *
FROM ranked
WHERE gmv_rank <= 3
ORDER BY event_date, gmv_rank;
