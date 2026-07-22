SELECT * FROM dws_daily_kpi ORDER BY event_date;
WITH ranked AS (SELECT *,DENSE_RANK() OVER(ORDER BY event_date DESC) day_rank FROM dws_daily_kpi),period AS(SELECT CASE WHEN day_rank<=7 THEN 'latest_7d' WHEN day_rank<=14 THEN 'previous_7d' END period,SUM(impressions) impressions,SUM(clicks) clicks,SUM(paid_orders) paid_orders,SUM(net_gmv) net_gmv FROM ranked WHERE day_rank<=14 GROUP BY 1) SELECT *,1.0*clicks/impressions ctr,1.0*paid_orders/clicks click_cvr FROM period;
SELECT * FROM ads_category_performance ORDER BY gmv_rank;
