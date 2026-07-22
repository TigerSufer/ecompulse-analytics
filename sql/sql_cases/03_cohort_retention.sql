-- 案例 03：按注册日计算 D1/D7/D14 留存
-- 一名用户同一天多次曝光只计一次活跃
WITH cohort AS (
    SELECT user_id, register_date AS cohort_date
    FROM raw_users
), active_days AS (
    SELECT DISTINCT user_id, event_date
    FROM raw_impressions
), retention AS (
    SELECT
        c.cohort_date,
        COUNT(DISTINCT c.user_id) AS cohort_users,
        COUNT(DISTINCT CASE
            WHEN a.event_date = date(c.cohort_date, '+1 day') THEN c.user_id
        END) AS d1_users,
        COUNT(DISTINCT CASE
            WHEN a.event_date = date(c.cohort_date, '+7 day') THEN c.user_id
        END) AS d7_users,
        COUNT(DISTINCT CASE
            WHEN a.event_date = date(c.cohort_date, '+14 day') THEN c.user_id
        END) AS d14_users
    FROM cohort c
    LEFT JOIN active_days a
      ON c.user_id = a.user_id
     AND a.event_date IN (
         date(c.cohort_date, '+1 day'),
         date(c.cohort_date, '+7 day'),
         date(c.cohort_date, '+14 day')
     )
    GROUP BY c.cohort_date
)
SELECT
    *,
    ROUND(1.0 * d1_users / NULLIF(cohort_users, 0), 4) AS d1_retention,
    ROUND(1.0 * d7_users / NULLIF(cohort_users, 0), 4) AS d7_retention,
    ROUND(1.0 * d14_users / NULLIF(cohort_users, 0), 4) AS d14_retention
FROM retention
ORDER BY cohort_date;
