import numpy as np
import pandas as pd
from .database import query_df
def detect_daily_anomalies(conn,window=14,threshold=3):
    df=query_df(conn,"SELECT event_date,ctr,click_cvr,net_gmv,impressions,clicks FROM dws_daily_kpi ORDER BY event_date");rows=[]
    for m in ["ctr","click_cvr","net_gmv"]:
        v=df[m].astype(float)
        for i in range(window,len(df)):
            h=v.iloc[i-window:i].to_numpy();med=float(np.median(h));mad=float(np.median(np.abs(h-med)));sig=max(1e-12,1.4826*mad);z=(float(v.iloc[i])-med)/sig
            if abs(z)>=threshold: rows.append({"event_date":df.loc[i,"event_date"],"metric":m,"actual":float(v.iloc[i]),"baseline_median":med,"robust_z":z,"direction":"up" if z>0 else "down","severity":"P1" if abs(z)>=5 else "P2"})
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["event_date","metric","actual","baseline_median","robust_z","direction","severity"])
def root_cause_breakdown(conn,anomaly_date,lookback_days=7):
    q=f"""WITH c AS(SELECT channel,device,category,COUNT(*) impressions,SUM(clicked) clicks,SUM(net_gmv) net_gmv FROM dwd_impression_detail WHERE event_date=:d GROUP BY channel,device,category),b AS(SELECT channel,device,category,COUNT(*)/{lookback_days}.0 impressions,SUM(clicked)/{lookback_days}.0 clicks,SUM(net_gmv)/{lookback_days}.0 net_gmv FROM dwd_impression_detail WHERE event_date>=date(:d,'-{lookback_days} day') AND event_date<:d GROUP BY channel,device,category) SELECT :d anomaly_date,c.channel,c.device,c.category,c.impressions current_impressions,ROUND(b.impressions,2) baseline_impressions,c.clicks current_clicks,ROUND(b.clicks,2) baseline_clicks,ROUND(1.0*c.clicks/c.impressions,6) current_ctr,ROUND(1.0*b.clicks/b.impressions,6) baseline_ctr,ROUND(c.clicks-b.clicks,2) click_gap,ROUND(c.net_gmv-b.net_gmv,2) gmv_gap FROM c JOIN b USING(channel,device,category) WHERE c.impressions>=5 AND b.impressions>=5 ORDER BY click_gap"""
    r=query_df(conn,q,{"d":anomaly_date});tot=abs(r.loc[r.click_gap<0,"click_gap"].sum());r["negative_gap_contribution"]=np.where(r.click_gap<0,abs(r.click_gap)/tot if tot else 0,0);return r
