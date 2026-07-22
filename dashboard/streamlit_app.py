import os,sqlite3,sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
def dbpath():
    d=os.getenv('ECOMPULSE_DB','data/sample/ecompulse_demo.db');return Path(sys.argv[sys.argv.index('--db')+1]) if '--db' in sys.argv else Path(d)
@st.cache_data
def q(db,sql,params=None):
    with sqlite3.connect(db) as c:return pd.read_sql_query(sql,c,params=params)
st.set_page_config(page_title='EcomPulse',layout='wide');st.title('EcomPulse｜短视频电商推荐增长分析平台');db=dbpath()
if not db.exists():st.error('请先运行 make demo');st.stop()
d=q(str(db),'SELECT * FROM dws_daily_kpi ORDER BY event_date');s=d[['impressions','clicks','paid_orders','net_gmv']].sum();cols=st.columns(5);cols[0].metric('曝光',f"{int(s.impressions):,}");cols[1].metric('CTR',f"{s.clicks/s.impressions:.2%}");cols[2].metric('Click CVR',f"{s.paid_orders/s.clicks:.2%}");cols[3].metric('支付订单',f"{int(s.paid_orders):,}");cols[4].metric('净 GMV',f"¥{s.net_gmv:,.0f}")
t1,t2,t3=st.tabs(['经营总览','A/B 实验','异常诊断'])
with t1:
    c1,c2=st.columns(2);c1.plotly_chart(px.line(d,x='event_date',y='net_gmv',markers=True,title='日净 GMV'),use_container_width=True);long=d.melt(id_vars='event_date',value_vars=['ctr','click_cvr'],var_name='metric',value_name='rate');c2.plotly_chart(px.line(long,x='event_date',y='rate',color='metric',title='转化率趋势'),use_container_width=True);cat=q(str(db),'SELECT * FROM ads_category_performance ORDER BY net_gmv DESC');st.plotly_chart(px.bar(cat,x='category',y='net_gmv',title='品类 GMV'),use_container_width=True)
with t2:
    e=q(str(db),"SELECT variant,COUNT(*) impressions,COUNT(DISTINCT user_id) users,SUM(clicked) clicks,SUM(paid) paid_orders,SUM(net_gmv) net_gmv FROM dwd_impression_detail WHERE experiment_phase='post' GROUP BY variant");e['ctr']=e.clicks/e.impressions;e['click_cvr']=e.paid_orders/e.clicks;e['rpu']=e.net_gmv/e.users;st.dataframe(e,use_container_width=True);st.plotly_chart(px.bar(e,x='variant',y=['ctr','click_cvr'],barmode='group'),use_container_width=True)
with t3:
    a=Path('reports/tables/anomalies.csv');r=Path('reports/tables/anomaly_root_cause.csv');
    if a.exists():st.dataframe(pd.read_csv(a),use_container_width=True)
    if r.exists():
        x=pd.read_csv(r).head(20);st.plotly_chart(px.bar(x,x='click_gap',y=x.channel+' / '+x.device+' / '+x.category,orientation='h'),use_container_width=True)
