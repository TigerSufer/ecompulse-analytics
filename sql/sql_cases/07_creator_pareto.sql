-- 案例 07：创作者 GMV 帕累托分析
WITH ranked AS (
    SELECT
        creator_id,
        net_gmv,
        ctr,
        avg_watch_ratio,
        ROW_NUMBER() OVER (ORDER BY net_gmv DESC) AS creator_rank,
        SUM(net_gmv) OVER (
            ORDER BY net_gmv DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_gmv,
        SUM(net_gmv) OVER () AS total_gmv,
        COUNT(*) OVER () AS total_creators
    FROM ads_creator_performance
)
SELECT
    creator_id,
    creator_rank,
    net_gmv,
    ctr,
    avg_watch_ratio,
    ROUND(cumulative_gmv / NULLIF(total_gmv, 0), 4) AS cumulative_gmv_share,
    ROUND(1.0 * creator_rank / total_creators, 4) AS cumulative_creator_share,
    CASE
        WHEN cumulative_gmv / NULLIF(total_gmv, 0) <= 0.80 THEN 'top_80_percent_gmv'
        ELSE 'long_tail'
    END AS pareto_group
FROM ranked
ORDER BY creator_rank;
