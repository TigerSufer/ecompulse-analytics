from .database import query_df

def daily_kpis(conn): return query_df(conn,"SELECT * FROM dws_daily_kpi ORDER BY event_date")
def category_performance(conn): return query_df(conn,"SELECT * FROM ads_category_performance ORDER BY gmv_rank")
def period_comparison(conn,days=7):
    return query_df(conn,f"""WITH r AS(SELECT *,DENSE_RANK() OVER(ORDER BY event_date DESC) day_rank FROM dws_daily_kpi),p AS(SELECT CASE WHEN day_rank<={days} THEN 'latest' ELSE 'previous' END period,SUM(impressions) impressions,SUM(clicks) clicks,SUM(paid_orders) paid_orders,SUM(net_gmv) net_gmv,SUM(exposure_uv) exposure_uv FROM r WHERE day_rank<={days*2} GROUP BY 1) SELECT period,impressions,clicks,paid_orders,ROUND(net_gmv,2) net_gmv,ROUND(1.0*clicks/impressions,6) ctr,ROUND(1.0*paid_orders/clicks,6) click_cvr,ROUND(1.0*net_gmv/exposure_uv,2) revenue_per_exposed_user FROM p ORDER BY CASE period WHEN 'previous' THEN 1 ELSE 2 END""")
def executive_snapshot(conn):
    r=conn.execute("SELECT MIN(event_date),MAX(event_date),SUM(impressions),SUM(clicks),SUM(paid_orders),ROUND(SUM(net_gmv),2),ROUND(1.0*SUM(clicks)/SUM(impressions),6),ROUND(1.0*SUM(paid_orders)/SUM(clicks),6),ROUND(1.0*SUM(net_gmv)/SUM(exposure_uv),2) FROM dws_daily_kpi").fetchone()
    return dict(zip(["start_date","end_date","impressions","clicks","paid_orders","net_gmv","ctr","click_cvr","revenue_per_exposed_user"],r))
