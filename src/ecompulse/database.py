from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Iterator
import pandas as pd
from .generator import GeneratedData

def connect(db_path:str|Path)->sqlite3.Connection:
    p=Path(db_path); p.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(p); c.execute("PRAGMA foreign_keys=ON"); c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA synchronous=NORMAL"); c.row_factory=sqlite3.Row; return c

def load_generated_data(conn:sqlite3.Connection,data:GeneratedData)->None:
    tables={"raw_users":data.users,"raw_items":data.items,"raw_contents":data.contents,"raw_experiment_assignments":data.experiment_assignments,"raw_impressions":data.impressions,"raw_event_log":data.event_log,"raw_orders":data.orders}
    with conn:
        for name,frame in tables.items(): frame.to_sql(name,conn,if_exists="replace",index=False,chunksize=5000,method=None)
        for s in ["CREATE UNIQUE INDEX IF NOT EXISTS idx_users_pk ON raw_users(user_id)","CREATE UNIQUE INDEX IF NOT EXISTS idx_items_pk ON raw_items(item_id)","CREATE UNIQUE INDEX IF NOT EXISTS idx_contents_pk ON raw_contents(content_id)","CREATE UNIQUE INDEX IF NOT EXISTS idx_imp_pk ON raw_impressions(impression_id)","CREATE INDEX IF NOT EXISTS idx_imp_date ON raw_impressions(event_date)","CREATE INDEX IF NOT EXISTS idx_imp_user ON raw_impressions(user_id)","CREATE INDEX IF NOT EXISTS idx_imp_exp ON raw_impressions(experiment_phase,variant)","CREATE INDEX IF NOT EXISTS idx_event_date_type ON raw_event_log(event_date,event_type)","CREATE INDEX IF NOT EXISTS idx_event_user_time ON raw_event_log(user_id,event_time)","CREATE UNIQUE INDEX IF NOT EXISTS idx_order_pk ON raw_orders(order_id)"]: conn.execute(s)

def execute_sql_file(conn,path): conn.executescript(Path(path).read_text(encoding="utf-8")); conn.commit()
def query_df(conn,sql,params=None): return pd.read_sql_query(sql,conn,params=params)
def iter_table(conn,table,chunksize=50000)->Iterator[pd.DataFrame]: yield from pd.read_sql_query(f"SELECT * FROM {table}",conn,chunksize=chunksize)
