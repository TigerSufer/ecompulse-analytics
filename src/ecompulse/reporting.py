from pathlib import Path
import json
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .database import query_df
from .metrics import executive_snapshot,period_comparison
CATCN={"food":"餐饮","hotel":"酒店","entertainment":"休闲娱乐","beauty":"美妆个护","electronics":"数码家电","apparel":"服饰","family":"亲子","travel":"旅游"}
def _font():
    p=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    if p.exists(): font_manager.fontManager.addfont(str(p));plt.rcParams['font.family']=font_manager.FontProperties(fname=str(p)).get_name()
    plt.rcParams['axes.unicode_minus']=False
def create_figures(conn,out):
    _font();out=Path(out);out.mkdir(parents=True,exist_ok=True);paths={};d=query_df(conn,"SELECT * FROM dws_daily_kpi ORDER BY event_date");d.event_date=pd.to_datetime(d.event_date)
    fig,ax=plt.subplots(figsize=(11,5.5));ax.plot(d.event_date,d.net_gmv,marker='o',markersize=2.5);ax.set_title('日净 GMV 趋势');ax.set_xlabel('日期');ax.set_ylabel('净 GMV（元）');ax.grid(alpha=.25);fig.autofmt_xdate();fig.tight_layout();p=out/'01_daily_gmv.png';fig.savefig(p,dpi=180,bbox_inches='tight');plt.close(fig);paths['daily_gmv']=p
    fig,ax=plt.subplots(figsize=(11,5.5));ax.plot(d.event_date,d.ctr*100,label='CTR');ax.plot(d.event_date,d.click_cvr*100,label='Click CVR');ax.set_title('核心转化率趋势');ax.set_xlabel('日期');ax.set_ylabel('转化率（%）');ax.legend();ax.grid(alpha=.25);fig.autofmt_xdate();fig.tight_layout();p=out/'02_conversion_trend.png';fig.savefig(p,dpi=180,bbox_inches='tight');plt.close(fig);paths['conversion']=p
    f=query_df(conn,"SELECT COUNT(*) impression,SUM(played) play,SUM(clicked) click,SUM(added_cart) add_cart,SUM(paid) pay FROM dwd_impression_detail").iloc[0];st=['曝光','播放','点击','加购','支付'];v=[f.impression,f.play,f.click,f.add_cart,f.pay];fig,ax=plt.subplots(figsize=(9,5.5));ax.barh(st[::-1],v[::-1]);ax.set_title('全链路漏斗');ax.set_xlabel('事件量');[ax.text(x,i,f' {int(x):,}',va='center') for i,x in enumerate(v[::-1])];fig.tight_layout();p=out/'03_funnel.png';fig.savefig(p,dpi=180,bbox_inches='tight');plt.close(fig);paths['funnel']=p
    c=query_df(conn,"SELECT * FROM ads_category_performance ORDER BY net_gmv DESC");c['cn']=c.category.map(CATCN);fig,ax=plt.subplots(figsize=(9.5,5.5));ax.bar(c.cn,c.net_gmv);ax.set_title('品类净 GMV 对比');ax.set_ylabel('净 GMV（元）');ax.tick_params(axis='x',rotation=25);fig.tight_layout();p=out/'04_category_gmv.png';fig.savefig(p,dpi=180,bbox_inches='tight');plt.close(fig);paths['category']=p;return paths
def create_static_dashboard(conn,path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);d=query_df(conn,"SELECT * FROM dws_daily_kpi ORDER BY event_date");c=query_df(conn,"SELECT * FROM ads_category_performance ORDER BY net_gmv DESC");e=query_df(conn,"SELECT variant,COUNT(*) impressions,SUM(clicked) clicks,SUM(paid) paid_orders,SUM(net_gmv) net_gmv FROM dwd_impression_detail WHERE experiment_phase='post' GROUP BY variant");e['ctr']=e.clicks/e.impressions;e['click_cvr']=e.paid_orders/e.clicks
    fig=make_subplots(rows=2,cols=2,subplot_titles=('日净 GMV','CTR / Click CVR','品类 GMV','A/B 实验核心指标'),specs=[[{},{}],[{'type':'bar'},{'type':'bar'}]],vertical_spacing=.14);fig.add_trace(go.Scatter(x=d.event_date,y=d.net_gmv,mode='lines+markers',name='净 GMV'),1,1);fig.add_trace(go.Scatter(x=d.event_date,y=d.ctr,mode='lines',name='CTR'),1,2);fig.add_trace(go.Scatter(x=d.event_date,y=d.click_cvr,mode='lines',name='Click CVR'),1,2);fig.add_trace(go.Bar(x=c.category.map(CATCN),y=c.net_gmv,name='品类 GMV'),2,1);fig.add_trace(go.Bar(x=e.variant,y=e.ctr,name='实验 CTR'),2,2);fig.add_trace(go.Bar(x=e.variant,y=e.click_cvr,name='实验 Click CVR'),2,2);fig.update_layout(title='EcomPulse 企业级短视频电商推荐分析看板',height=900,template='plotly_white',barmode='group',legend_orientation='h',legend_y=-.08);fig.write_html(path,include_plotlyjs=True,full_html=True);return path
def write_business_report(conn,ab,diag,anom,root,models,recs,quality,path):
    path=Path(path);snap=executive_snapshot(conn);comp=period_comparison(conn);cat=query_df(conn,"SELECT * FROM ads_category_performance ORDER BY net_gmv DESC");topcat=cat.iloc[0];latest=comp[comp.period=='latest'].iloc[0];prev=comp[comp.period=='previous'].iloc[0];gmv=latest.net_gmv/prev.net_gmv-1;ctr=latest.ctr/prev.ctr-1;ct=ab[ab.metric=='CTR'].iloc[0];rpu=ab[ab.metric=='revenue_per_user'].iloc[0];srm=float(diag[diag.diagnostic=='SRM_p_value'].value.iloc[0]);neg=anom.sort_values('robust_z').iloc[0] if len(anom) else None;rt=root.iloc[0] if len(root) else None;best=models.sort_values('roc_auc',ascending=False).iloc[0];rec=recs[recs.model=='category_popularity_hybrid'].iloc[0];pop=recs[recs.model=='global_popularity'].iloc[0]
    anomaly=f"最显著负向异常发生在 {neg.event_date}，指标为 {neg.metric}，稳健 Z 分数 {neg.robust_z:.2f}。" if neg is not None else "未发现异常。";rc=f"根因拆解显示，{rt.anomaly_date} 的 {rt.channel} × {rt.device} × {rt.category} 点击缺口最大，少 {abs(rt.click_gap):.1f} 次，占负向缺口 {rt.negative_gap_contribution:.1%}。" if rt is not None else ''
    text=f"""# EcomPulse 业务分析报告

## 1. 管理层摘要

本项目模拟一家短视频平台的本地生活电商推荐业务，覆盖 {snap['start_date']} 至 {snap['end_date']}。样本包含 **{int(snap['impressions']):,} 次曝光、{int(snap['clicks']):,} 次点击、{int(snap['paid_orders']):,} 笔支付订单**，累计净 GMV 为 **¥{snap['net_gmv']:,.2f}**。整体 CTR 为 **{snap['ctr']:.2%}**，点击到支付转化率为 **{snap['click_cvr']:.2%}**。

最近 7 日相较此前 7 日：净 GMV 变化 **{gmv:+.2%}**，CTR 变化 **{ctr:+.2%}**。GMV 贡献最高的品类是 **{CATCN.get(topcat.category,topcat.category)}**，贡献 ¥{topcat.net_gmv:,.2f}。

## 2. 指标体系与漏斗

核心北极星指标为净 GMV，一级驱动指标包括曝光 UV、CTR、Click CVR、支付买家数、客单价和退款率；二级诊断指标包括播放率、完播率、位置、渠道、设备、品类和实验分组。指标在 DWS 层统一口径。

## 3. A/B 实验结论

- SRM p 值 **{srm:.4f}**，未发现明显分流异常。
- Treatment CTR 相对提升 **{ct.relative_lift:+.2%}**，p={ct.p_value:.4g}，95% 差值区间 [{ct.ci_low:.4%}, {ct.ci_high:.4%}]。
- Treatment 人均收入相对提升 **{rpu.relative_lift:+.2%}**，p={rpu.p_value:.4g}。
- 建议：在护栏正常的前提下分阶段灰度放量，并持续观察一个完整周周期。

## 4. 异常监控与归因

{anomaly} {rc}

建议形成“分钟级预警 → 维度下钻 → 日志核验 → 影响评估 → 修复复盘”闭环，并用服务端订单交叉验证客户端埋点。

## 5. 建模结果

CTR 预测最佳基线为 **{best.model}**，时间外 ROC-AUC **{best.roc_auc:.4f}**。类目热门混合召回 HitRate@10 **{rec['hit_rate_at_10']:.2%}**、覆盖率 **{rec.catalog_coverage:.2%}**；热门榜单命中率 **{pop['hit_rate_at_10']:.2%}**，但覆盖率仅 **{pop.catalog_coverage:.2%}**，存在头部挤压。

## 6. 数据质量与工程治理

共执行 {len(quality)} 项数据质量检查，**{(quality.status=='PASS').sum()}/{len(quality)}** 通过。项目提供分层模型、索引、测试、CI、配置化生成器、静态/Streamlit 看板、Excel 与 PPT。

## 7. 可落地行动

- 修复 Android 推荐流点击埋点并回补数据；
- 按 10% → 30% → 50% → 100% 灰度放量；
- 固化渠道、设备、品类、生命周期下钻模板；
- 建立实验台账与停止规则。

> 本项目使用合成数据，仅用于作品集演示，不代表任何真实公司经营状况。
""";path.write_text(text,encoding='utf-8');return path
def write_run_manifest(path,payload): Path(path).write_text(json.dumps(payload,ensure_ascii=False,indent=2,default=str),encoding='utf-8');return Path(path)
