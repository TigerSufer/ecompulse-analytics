DROP TABLE IF EXISTS dwd_impression_detail;
CREATE TABLE dwd_impression_detail AS
SELECT i.*,u.city_tier user_city_tier,u.age_group,u.gender,u.acquisition_channel,u.membership_level,u.interest_category,u.price_sensitivity,
CASE WHEN julianday(i.event_date)-julianday(u.register_date)<=30 THEN 'new' ELSE 'existing' END user_lifecycle,
p.merchant_id,p.price,p.discount_rate,p.item_quality,p.commission_rate,c.creator_id,c.content_quality
FROM raw_impressions i JOIN raw_users u USING(user_id) JOIN raw_items p USING(item_id) JOIN raw_contents c USING(content_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_dwd_imp_pk ON dwd_impression_detail(impression_id);
CREATE INDEX IF NOT EXISTS idx_dwd_date ON dwd_impression_detail(event_date);
CREATE INDEX IF NOT EXISTS idx_dwd_dim ON dwd_impression_detail(event_date,channel,device,category);

DROP TABLE IF EXISTS dws_daily_kpi;
CREATE TABLE dws_daily_kpi AS SELECT event_date,COUNT(*) impressions,COUNT(DISTINCT user_id) exposure_uv,SUM(played) plays,SUM(clicked) clicks,SUM(added_cart) add_carts,SUM(ordered) orders,SUM(paid) paid_orders,COUNT(DISTINCT CASE WHEN paid=1 THEN user_id END) buyers,SUM(refunded) refund_orders,ROUND(SUM(gross_amount),2) gross_gmv,ROUND(SUM(refund_amount),2) refund_amount,ROUND(SUM(net_gmv),2) net_gmv,ROUND(1.0*SUM(played)/COUNT(*),6) play_rate,ROUND(1.0*SUM(clicked)/COUNT(*),6) ctr,ROUND(1.0*SUM(added_cart)/NULLIF(SUM(clicked),0),6) click_to_cart_rate,ROUND(1.0*SUM(paid)/NULLIF(SUM(clicked),0),6) click_cvr,ROUND(1.0*SUM(paid)/COUNT(*),6) impression_cvr,ROUND(1.0*SUM(refunded)/NULLIF(SUM(paid),0),6) refund_rate,ROUND(1.0*SUM(net_gmv)/NULLIF(SUM(paid),0),2) aov,ROUND(1.0*SUM(net_gmv)/COUNT(DISTINCT user_id),2) revenue_per_exposed_user,ROUND(AVG(watch_ratio),6) avg_watch_ratio FROM dwd_impression_detail GROUP BY event_date ORDER BY event_date;

DROP TABLE IF EXISTS dws_daily_dimension_kpi;
CREATE TABLE dws_daily_dimension_kpi AS SELECT event_date,channel,device,category,variant,experiment_phase,COUNT(*) impressions,COUNT(DISTINCT user_id) users,SUM(clicked) clicks,SUM(paid) paid_orders,ROUND(SUM(net_gmv),2) net_gmv,ROUND(1.0*SUM(clicked)/COUNT(*),6) ctr,ROUND(1.0*SUM(paid)/NULLIF(SUM(clicked),0),6) click_cvr,ROUND(1.0*SUM(net_gmv)/COUNT(DISTINCT user_id),2) revenue_per_user FROM dwd_impression_detail GROUP BY event_date,channel,device,category,variant,experiment_phase;

DROP TABLE IF EXISTS dws_user_value;
CREATE TABLE dws_user_value AS SELECT user_id,MIN(event_date) first_active_date,MAX(event_date) last_active_date,COUNT(*) impressions,SUM(clicked) clicks,SUM(paid) paid_orders,ROUND(SUM(net_gmv),2) net_gmv,COUNT(DISTINCT event_date) active_days,ROUND(1.0*SUM(clicked)/COUNT(*),6) ctr,ROUND(1.0*SUM(paid)/NULLIF(SUM(clicked),0),6) click_cvr,CASE WHEN SUM(net_gmv)>=1000 OR SUM(paid)>=4 THEN 'high_value' WHEN SUM(clicked)>=6 AND SUM(paid)=0 THEN 'high_intent_no_purchase' WHEN COUNT(DISTINCT event_date)>=5 THEN 'active_non_buyer' ELSE 'low_activity' END user_segment FROM dwd_impression_detail GROUP BY user_id;

DROP TABLE IF EXISTS ads_funnel_daily;
CREATE TABLE ads_funnel_daily AS SELECT event_date,1 stage_order,'impression' stage,COUNT(*) users_or_events FROM dwd_impression_detail GROUP BY event_date UNION ALL SELECT event_date,2,'play',SUM(played) FROM dwd_impression_detail GROUP BY event_date UNION ALL SELECT event_date,3,'click',SUM(clicked) FROM dwd_impression_detail GROUP BY event_date UNION ALL SELECT event_date,4,'add_cart',SUM(added_cart) FROM dwd_impression_detail GROUP BY event_date UNION ALL SELECT event_date,5,'pay',SUM(paid) FROM dwd_impression_detail GROUP BY event_date;

DROP TABLE IF EXISTS ads_category_performance;
CREATE TABLE ads_category_performance AS SELECT category,COUNT(*) impressions,COUNT(DISTINCT user_id) users,SUM(clicked) clicks,SUM(paid) paid_orders,ROUND(SUM(net_gmv),2) net_gmv,ROUND(1.0*SUM(clicked)/COUNT(*),6) ctr,ROUND(1.0*SUM(paid)/NULLIF(SUM(clicked),0),6) click_cvr,ROUND(1.0*SUM(net_gmv)/NULLIF(SUM(paid),0),2) aov,RANK() OVER(ORDER BY SUM(net_gmv) DESC) gmv_rank FROM dwd_impression_detail GROUP BY category ORDER BY gmv_rank;

DROP TABLE IF EXISTS ads_creator_performance;
CREATE TABLE ads_creator_performance AS SELECT creator_id,COUNT(*) impressions,SUM(played) plays,SUM(clicked) clicks,SUM(paid) paid_orders,ROUND(SUM(net_gmv),2) net_gmv,ROUND(AVG(content_quality),4) avg_content_quality,ROUND(AVG(watch_ratio),4) avg_watch_ratio,ROUND(1.0*SUM(clicked)/COUNT(*),6) ctr,ROW_NUMBER() OVER(ORDER BY SUM(net_gmv) DESC) gmv_rank FROM dwd_impression_detail GROUP BY creator_id;

DROP TABLE IF EXISTS ads_new_user_cohort;
CREATE TABLE ads_new_user_cohort AS WITH f AS(SELECT user_id,MIN(event_date) cohort_date FROM dwd_impression_detail GROUP BY user_id),a AS(SELECT DISTINCT d.user_id,f.cohort_date,d.event_date,CAST(julianday(d.event_date)-julianday(f.cohort_date) AS INTEGER) day_n FROM dwd_impression_detail d JOIN f USING(user_id)) SELECT cohort_date,COUNT(DISTINCT user_id) cohort_users,COUNT(DISTINCT CASE WHEN day_n=1 THEN user_id END) d1_users,COUNT(DISTINCT CASE WHEN day_n=7 THEN user_id END) d7_users,COUNT(DISTINCT CASE WHEN day_n=14 THEN user_id END) d14_users,ROUND(1.0*COUNT(DISTINCT CASE WHEN day_n=1 THEN user_id END)/COUNT(DISTINCT user_id),6) d1_retention,ROUND(1.0*COUNT(DISTINCT CASE WHEN day_n=7 THEN user_id END)/COUNT(DISTINCT user_id),6) d7_retention,ROUND(1.0*COUNT(DISTINCT CASE WHEN day_n=14 THEN user_id END)/COUNT(DISTINCT user_id),6) d14_retention FROM a GROUP BY cohort_date ORDER BY cohort_date;
