-- 案例 05：用户最长连续活跃天数（gaps and islands）
WITH active_days AS (
    SELECT DISTINCT user_id, event_date
    FROM raw_impressions
), numbered AS (
    SELECT
        user_id,
        event_date,
        ROW_NUMBER() OVER (
            PARTITION BY user_id ORDER BY event_date
        ) AS rn
    FROM active_days
), islands AS (
    SELECT
        user_id,
        event_date,
        date(event_date, printf('-%d day', rn)) AS island_key
    FROM numbered
), streaks AS (
    SELECT
        user_id,
        MIN(event_date) AS streak_start,
        MAX(event_date) AS streak_end,
        COUNT(*) AS consecutive_days
    FROM islands
    GROUP BY user_id, island_key
), ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY consecutive_days DESC, streak_end DESC
        ) AS rn
    FROM streaks
)
SELECT user_id, streak_start, streak_end, consecutive_days
FROM ranked
WHERE rn = 1
ORDER BY consecutive_days DESC, user_id
LIMIT 100;
