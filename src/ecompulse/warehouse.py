from __future__ import annotations
import sqlite3
from pathlib import Path
import pandas as pd
from .database import execute_sql_file,query_df

def build_warehouse(conn,project_root): execute_sql_file(conn,Path(project_root)/"sql/00_warehouse_models.sql")
def run_data_quality_checks(conn):
    checks=[]
    def add(name,q,expected,fn):
        v=conn.execute(q).fetchone()[0]; checks.append({"check_name":name,"observed_value":v,"expected":expected,"status":"PASS" if fn(v) else "FAIL"})
    add("impression_id uniqueness","SELECT COUNT(*)-COUNT(DISTINCT impression_id) FROM raw_impressions","0 duplicates",lambda x:x==0)
    add("user foreign key coverage","SELECT COUNT(*) FROM raw_impressions i LEFT JOIN raw_users u USING(user_id) WHERE u.user_id IS NULL","0 orphan rows",lambda x:x==0)
    add("item foreign key coverage","SELECT COUNT(*) FROM raw_impressions i LEFT JOIN raw_items p USING(item_id) WHERE p.item_id IS NULL","0 orphan rows",lambda x:x==0)
    add("funnel monotonicity","SELECT COUNT(*) FROM raw_impressions WHERE clicked>played OR added_cart>clicked OR ordered>clicked OR paid>ordered OR refunded>paid","0 invalid paths",lambda x:x==0)
    add("non-negative GMV","SELECT COUNT(*) FROM raw_impressions WHERE gross_amount<0 OR refund_amount<0 OR net_gmv<0","0 invalid amounts",lambda x:x==0)
    add("watch ratio range","SELECT COUNT(*) FROM raw_impressions WHERE watch_ratio<0 OR watch_ratio>1.001","0 out-of-range rows",lambda x:x==0)
    add("experiment assignment consistency","SELECT COUNT(*) FROM (SELECT user_id,COUNT(DISTINCT variant) variants FROM raw_impressions GROUP BY user_id HAVING variants>1)","0 users with multiple variants",lambda x:x==0)
    add("critical null rate","SELECT COUNT(*) FROM raw_impressions WHERE event_date IS NULL OR user_id IS NULL OR item_id IS NULL OR channel IS NULL OR device IS NULL","0 critical nulls",lambda x:x==0)
    return pd.DataFrame(checks)
def export_core_tables(conn,output_dir):
    p=Path(output_dir); p.mkdir(parents=True,exist_ok=True); out={}
    for t in ["dws_daily_kpi","ads_category_performance","dws_user_value","ads_new_user_cohort","ads_creator_performance"]:
        path=p/f"{t}.csv"; query_df(conn,f"SELECT * FROM {t}").to_csv(path,index=False,encoding="utf-8-sig"); out[t]=path
    return out
