-- 案例 04：事件路径与前后行为
-- 可用于发现异常顺序，例如 pay 前没有 order
WITH sequenced AS (
    SELECT
        user_id,
        session_id,
        event_id,
        event_time,
        event_type,
        LAG(event_type) OVER (
            PARTITION BY user_id, session_id
            ORDER BY event_time, event_id
        ) AS previous_event,
        LEAD(event_type) OVER (
            PARTITION BY user_id, session_id
            ORDER BY event_time, event_id
        ) AS next_event
    FROM raw_event_log
)
SELECT
    COALESCE(previous_event, 'SESSION_START') AS from_event,
    event_type AS current_event,
    COALESCE(next_event, 'SESSION_END') AS to_event,
    COUNT(*) AS transitions
FROM sequenced
GROUP BY from_event, current_event, to_event
ORDER BY transitions DESC;
