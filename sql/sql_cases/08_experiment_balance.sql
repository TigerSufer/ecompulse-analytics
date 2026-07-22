-- 案例 08：实验分流规模和用户基线平衡
-- 先将用户固定到唯一 variant，避免重复曝光导致样本量误计
WITH assignment AS (
    SELECT user_id, MIN(variant) AS variant
    FROM raw_impressions
    WHERE experiment_phase = 'post'
      AND variant IN ('control', 'treatment')
    GROUP BY user_id
), user_level AS (
    SELECT
        a.variant,
        u.user_id,
        u.activity_score,
        u.price_sensitivity,
        CASE WHEN u.preferred_device = 'Android' THEN 1 ELSE 0 END AS is_android,
        CASE WHEN u.membership_level <> 'normal' THEN 1 ELSE 0 END AS is_member
    FROM assignment a
    JOIN raw_users u USING (user_id)
)
SELECT
    variant,
    COUNT(*) AS users,
    ROUND(AVG(activity_score), 4) AS avg_activity_score,
    ROUND(AVG(price_sensitivity), 4) AS avg_price_sensitivity,
    ROUND(AVG(is_android), 4) AS android_share,
    ROUND(AVG(is_member), 4) AS member_share,
    ROUND(1.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS observed_allocation
FROM user_level
GROUP BY variant
ORDER BY variant;
