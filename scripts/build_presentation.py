from pathlib import Path
from math import ceil
from PIL import Image
import sqlite3
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE

ROOT=Path('/mnt/data/ecompulse-analytics')
OUT=ROOT/'reports/deliverables/EcomPulse_Project_Presentation.pptx'
ASSET=ROOT/'docs/assets/ppt'
FIG=ROOT/'reports/figures'
FONT='Noto Sans CJK SC'

# Theme
NAVY='0F172A'; NAVY2='1E293B'; TEAL='0F766E'; TEAL2='14B8A6'; BLUE='0284C7'; SKY='E0F2FE'
WHITE='FFFFFF'; LIGHT='F8FAFC'; BORDER='CBD5E1'; SLATE='475569'; MUTED='64748B'; GOLD='F59E0B';
LIGHT_GOLD='FEF3C7'; RED='DC2626'; LIGHT_RED='FEE2E2'; GREEN='15803D'; LIGHT_TEAL='CCFBF1'

prs=Presentation()
prs.slide_width=Inches(13.333)
prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]


def rgb(hexstr):
    hexstr=hexstr.replace('#','')
    return RGBColor(int(hexstr[0:2],16),int(hexstr[2:4],16),int(hexstr[4:6],16))

def set_bg(slide,color=WHITE):
    fill=slide.background.fill; fill.solid(); fill.fore_color.rgb=rgb(color)

def add_rect(slide,x,y,w,h,fill=WHITE,line=BORDER,radius=True,line_width=1):
    shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb=rgb(fill)
    shape.line.color.rgb=rgb(line); shape.line.width=Pt(line_width)
    return shape

def add_text(slide,text,x,y,w,h,size=18,color=NAVY,bold=False,align=PP_ALIGN.LEFT,valign=MSO_ANCHOR.TOP,
             font=FONT,margin=0.06,fill=None,line=None,radius=False,italic=False):
    if fill is not None:
        shape=add_rect(slide,x,y,w,h,fill=fill,line=line or fill,radius=radius,line_width=0.8)
    else:
        shape=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=shape.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=Inches(margin)
    tf.vertical_anchor=valign
    p=tf.paragraphs[0]; p.alignment=align
    r=p.add_run(); r.text=text
    f=r.font; f.name=font; f.size=Pt(size); f.bold=bold; f.italic=italic; f.color.rgb=rgb(color)
    return shape

def add_rich_text(slide,runs,x,y,w,h,size=18,align=PP_ALIGN.LEFT,valign=MSO_ANCHOR.TOP,fill=None,line=None,radius=False,margin=0.06):
    shape=add_rect(slide,x,y,w,h,fill=fill,line=line or fill,radius=radius) if fill else slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=shape.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=Inches(margin); tf.vertical_anchor=valign
    p=tf.paragraphs[0]; p.alignment=align
    for item in runs:
        text=item.get('text',''); r=p.add_run(); r.text=text
        f=r.font; f.name=FONT; f.size=Pt(item.get('size',size)); f.bold=item.get('bold',False); f.italic=item.get('italic',False); f.color.rgb=rgb(item.get('color',NAVY))
    return shape

def add_title(slide,title,subtitle=None,num=None):
    add_text(slide,title,0.55,0.28,11.8,0.48,size=27,bold=True,color=NAVY)
    slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.88), Inches(1.15), Inches(0.055)).fill.solid()
    bar=slide.shapes[-1]; bar.fill.fore_color.rgb=rgb(TEAL2); bar.line.fill.background()
    if subtitle:
        add_text(slide,subtitle,1.83,0.76,10.3,0.28,size=10.5,color=MUTED,valign=MSO_ANCHOR.MIDDLE)
    if num is not None:
        add_text(slide,f'{num:02d}',12.15,0.24,0.55,0.38,size=13,bold=True,color=TEAL,align=PP_ALIGN.RIGHT,valign=MSO_ANCHOR.MIDDLE)

def add_footer(slide,slide_no):
    add_text(slide,'EcomPulse · 独立作品集项目 · 合成数据',0.55,7.15,5.4,0.18,size=8.5,color=MUTED,valign=MSO_ANCHOR.MIDDLE)
    add_text(slide,str(slide_no),12.35,7.15,0.4,0.18,size=8.5,color=MUTED,align=PP_ALIGN.RIGHT,valign=MSO_ANCHOR.MIDDLE)

def add_picture_contain(slide,path,x,y,w,h):
    path=Path(path)
    with Image.open(path) as im:
        iw,ih=im.size
    scale=min(w/iw,h/ih)
    pw,ph=iw*scale,ih*scale
    px=x+(w-pw)/2; py=y+(h-ph)/2
    return slide.shapes.add_picture(str(path),Inches(px),Inches(py),Inches(pw),Inches(ph))

def add_card(slide,x,y,w,h,label,value,sub=None,accent=TEAL,fill=WHITE,value_size=24):
    sh=add_rect(slide,x,y,w,h,fill=fill,line=BORDER,radius=True,line_width=0.8)
    # accent strip
    strip=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(0.08),Inches(h))
    strip.fill.solid(); strip.fill.fore_color.rgb=rgb(accent); strip.line.fill.background()
    add_text(slide,label,x+0.22,y+0.10,w-0.34,0.23,size=10,color=MUTED,bold=True)
    add_text(slide,value,x+0.22,y+0.34,w-0.34,0.36,size=value_size,color=NAVY,bold=True,valign=MSO_ANCHOR.MIDDLE)
    if sub:
        add_text(slide,sub,x+0.22,y+h-0.25,w-0.34,0.17,size=8.2,color=MUTED,valign=MSO_ANCHOR.MIDDLE)
    return sh

def add_bullet_list(slide,items,x,y,w,h,size=14,color=NAVY,bullet_color=TEAL2,gap=0.43):
    for i,item in enumerate(items):
        yy=y+i*gap
        circ=slide.shapes.add_shape(MSO_SHAPE.OVAL,Inches(x),Inches(yy+0.08),Inches(0.12),Inches(0.12))
        circ.fill.solid(); circ.fill.fore_color.rgb=rgb(bullet_color); circ.line.fill.background()
        add_text(slide,item,x+0.22,yy,w-0.22,gap,size=size,color=color,valign=MSO_ANCHOR.MIDDLE)

def add_pill(slide,text,x,y,w,fill=LIGHT_TEAL,color=TEAL,size=10):
    return add_text(slide,text,x,y,w,0.34,size=size,color=color,bold=True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE,fill=fill,line=fill,radius=True,margin=0.02)

def connector(slide,x1,y1,x2,y2,color=BORDER,width=1.4,dash=False):
    line=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
    line.line.color.rgb=rgb(color); line.line.width=Pt(width)
    if dash: line.line.dash_style=MSO_LINE_DASH_STYLE.DASH
    return line

# data
con=sqlite3.connect(ROOT/'data/sample/ecompulse_demo.db')
row=con.execute('select count(*),sum(played),sum(clicked),sum(added_cart),sum(ordered),sum(paid),sum(refunded),round(sum(net_gmv),2) from dwd_impression_detail').fetchone()
con.close()
impressions,plays,clicks,carts,orders,paid,refunds,net_gmv=row
ab=pd.read_csv(ROOT/'reports/tables/ab_test_results.csv')
ctr=ab[ab.metric=='CTR'].iloc[0]; buyer=ab[ab.metric=='buyer_rate'].iloc[0]; rpu=ab[ab.metric=='revenue_per_user'].iloc[0]
models=pd.read_csv(ROOT/'reports/tables/ctr_model_metrics.csv')
rec=pd.read_csv(ROOT/'reports/tables/recommender_metrics.csv')

# Slide 1 cover
slide=prs.slides.add_slide(blank); set_bg(slide,NAVY)
# decorative blocks
for x,y,w,h,c in [(9.8,-0.6,4.2,4.2,NAVY2),(10.7,3.8,3.4,3.4,TEAL),(8.9,5.8,2.0,2.0,BLUE)]:
    sh=slide.shapes.add_shape(MSO_SHAPE.OVAL,Inches(x),Inches(y),Inches(w),Inches(h)); sh.fill.solid(); sh.fill.fore_color.rgb=rgb(c); sh.line.fill.background()
add_pill(slide,'ENTERPRISE ANALYTICS PORTFOLIO',0.72,0.72,3.4,fill=TEAL,color=WHITE,size=10.5)
add_text(slide,'EcomPulse',0.72,1.47,8.3,0.9,size=42,bold=True,color=WHITE,valign=MSO_ANCHOR.MIDDLE)
add_text(slide,'企业级短视频电商推荐增长分析平台',0.72,2.35,8.7,0.65,size=25,bold=True,color='CCFBF1')
add_text(slide,'SQL 数仓  ·  指标体系  ·  漏斗留存  ·  A/B 实验  ·  异常归因  ·  CTR/推荐模型  ·  可视化交付',0.75,3.18,10.3,0.5,size=13,color='CBD5E1')
# stat chips
chip_data=[('75,000','曝光'),('+17.31%','实验 CTR Lift'),('0.7447','时间外 AUC'),('8 / 8','质量检查')]
for i,(v,l) in enumerate(chip_data):
    x=0.75+i*2.55
    add_rect(slide,x,4.18,2.25,1.18,fill=NAVY2,line='334155',radius=True)
    add_text(slide,v,x+0.16,4.35,1.93,0.42,size=23,bold=True,color=WHITE,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE)
    add_text(slide,l,x+0.16,4.82,1.93,0.25,size=9.5,color='94A3B8',align=PP_ALIGN.CENTER)
add_text(slide,'独立作品集项目  ·  固定随机种子合成数据  ·  可一键重建与 GitHub 发布',0.75,6.43,9.8,0.32,size=11,color='94A3B8')
add_text(slide,'2026',11.65,6.45,0.75,0.3,size=12,bold=True,color=WHITE,align=PP_ALIGN.RIGHT)

# Slide 2
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'从招聘要求到项目证据','三类岗位共同要求被整合为一条端到端分析闭环',2)
add_text(slide,'岗位高频能力',0.65,1.15,3.5,0.36,size=14,bold=True,color=SLATE)
add_text(slide,'EcomPulse 可验证证据',5.0,1.15,7.65,0.36,size=14,bold=True,color=SLATE)
rows=[
('SQL / 窗口函数 / 多表关联','ODS-DWD-DWS-ADS 四层数仓 + 12 个复杂 SQL 案例'),
('经营指标 / 漏斗 / 用户行为','18 项指标字典；曝光→支付漏斗、留存、品类、创作者分析'),
('A/B 实验与统计判断','样本量、SRM、两比例 Z、Welch t、置信区间与灰度决策'),
('埋点监控 / 异常归因','滚动中位数 + MAD；渠道×设备×品类点击缺口贡献'),
('Python / 建模 / 推荐','pandas、SciPy、scikit-learn；CTR 模型、Item-CF、混合召回'),
('报表沟通 / 项目工程化','HTML/Streamlit、Excel、PPT、Notebook、pytest、CI、Docker'),
]
for i,(a,b) in enumerate(rows):
    y=1.62+i*0.79
    add_rect(slide,0.65,y,3.55,0.58,fill=LIGHT,line=BORDER,radius=True)
    add_text(slide,a,0.84,y+0.09,3.15,0.4,size=13,bold=True,color=NAVY,valign=MSO_ANCHOR.MIDDLE)
    connector(slide,4.28,y+0.29,4.85,y+0.29,color=TEAL2,width=2)
    add_rect(slide,5.0,y,7.65,0.58,fill=WHITE,line='A7F3D0',radius=True)
    add_text(slide,b,5.22,y+0.08,7.18,0.42,size=12.3,color=NAVY,valign=MSO_ANCHOR.MIDDLE)
add_text(slide,'项目定位：不是一次性的 Kaggle EDA，而是“需求 → 数据 → 指标 → 分析 → 决策 → 交付 → 验证”的完整链路。',0.65,6.55,12.0,0.42,size=13,bold=True,color=TEAL,fill=LIGHT_TEAL,line=LIGHT_TEAL,radius=True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE)
add_footer(slide,2)

# Slide 3
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'业务问题与指标树','北极星指标为净 GMV，CTR 是驱动指标而不是最终目标',3)
add_text(slide,'用户转化链路',0.65,1.12,4.0,0.35,size=14,bold=True,color=SLATE)
stages=[('曝光',impressions),('播放',plays),('点击',clicks),('加购',carts),('下单',orders),('支付',paid),('退款',refunds)]
start_x=0.65
for i,(name,val) in enumerate(stages):
    x=start_x+i*1.78
    fill=LIGHT_TEAL if i<6 else LIGHT_RED; accent=TEAL if i<6 else RED
    add_rect(slide,x,1.62,1.45,0.82,fill=fill,line=accent,radius=True)
    add_text(slide,name,x+0.08,1.72,1.29,0.25,size=12,bold=True,color=accent,align=PP_ALIGN.CENTER)
    add_text(slide,f'{val:,}',x+0.08,2.02,1.29,0.25,size=15,bold=True,color=NAVY,align=PP_ALIGN.CENTER)
    if i<len(stages)-1:
        connector(slide,x+1.45,2.03,x+1.73,2.03,color=BORDER,width=1.8)

# Metric tree
add_text(slide,'北极星指标树',0.65,2.82,4.0,0.35,size=14,bold=True,color=SLATE)
add_rect(slide,0.65,3.28,3.0,1.0,fill=NAVY,line=NAVY,radius=True)
add_text(slide,'净 GMV',0.85,3.46,2.6,0.31,size=20,bold=True,color=WHITE,align=PP_ALIGN.CENTER)
add_text(slide,f'¥{net_gmv:,.2f}',0.85,3.82,2.6,0.25,size=12,color='CCFBF1',align=PP_ALIGN.CENTER)
# drivers
metric_boxes=[('曝光 UV','流量规模'),('CTR','点击效率'),('Click CVR','支付承接'),('AOV','订单价值'),('退款率','质量护栏')]
for i,(m,s) in enumerate(metric_boxes):
    x=4.05+i*1.72
    add_rect(slide,x,3.3,1.48,0.94,fill=WHITE,line=BORDER,radius=True)
    add_text(slide,m,x+0.06,3.43,1.36,0.25,size=12,bold=True,color=TEAL,align=PP_ALIGN.CENTER)
    add_text(slide,s,x+0.06,3.78,1.36,0.22,size=9,color=MUTED,align=PP_ALIGN.CENTER)
    connector(slide,3.65,3.78,x,3.78,color=BORDER,width=1.2)

# business questions
add_text(slide,'项目要回答的 4 个管理问题',0.65,4.75,5.0,0.35,size=14,bold=True,color=SLATE)
questions=[
('01','流量、转化和 GMV 是否健康？'),('02','推荐排序 V2 是否值得上线？'),
('03','指标突降是真实业务变化还是埋点故障？'),('04','哪些用户、品类、内容与商品值得优先运营？')]
for i,(n,q) in enumerate(questions):
    x=0.65+(i%2)*6.05; y=5.18+(i//2)*0.73
    add_rect(slide,x,y,5.72,0.56,fill=LIGHT,line=BORDER,radius=True)
    add_pill(slide,n,x+0.12,y+0.11,0.45,fill=TEAL,color=WHITE,size=9)
    add_text(slide,q,x+0.7,y+0.08,4.82,0.4,size=12.2,color=NAVY,valign=MSO_ANCHOR.MIDDLE)
add_footer(slide,3)

# Slide 4 architecture
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'数据与工程架构','从原始事实到管理交付，指标可追溯、可复现、可测试',4)
add_rect(slide,0.55,1.18,12.23,5.42,fill=WHITE,line=BORDER,radius=True)
add_picture_contain(slide,ROOT/'docs/assets/architecture.png',0.75,1.35,11.82,4.72)
for i,(t,c) in enumerate([('明细可追溯',LIGHT_TEAL),('口径统一',SKY),('自动测试',LIGHT_GOLD),('一键重建',LIGHT_RED)]):
    add_pill(slide,t,1.05+i*3.02,6.08,2.5,fill=c,color=NAVY,size=11)
add_footer(slide,4)

# Slide 5 business overview
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'经营全景：规模、转化与品类','60 天模拟经营快照；所有数字来自统一 DWS/ADS 口径',5)
for i,(label,val,sub,accent) in enumerate([
('净 GMV',f'¥{net_gmv:,.0f}','旅游品类贡献 ¥58,667',TEAL),('整体 CTR','9.19%','最近 7 日 +0.85%',BLUE),
('Click CVR','8.62%','最近 7 日 7.41%',GOLD),('支付订单',f'{paid:,}','退款订单 37',TEAL2)]):
    add_card(slide,0.65+i*3.08,1.13,2.82,1.12,label,val,sub,accent=accent,value_size=21)
# images
add_rect(slide,0.65,2.52,7.0,3.95,fill=WHITE,line=BORDER,radius=True)
add_picture_contain(slide,FIG/'01_daily_gmv.png',0.82,2.66,6.66,3.58)
add_rect(slide,7.87,2.52,4.81,3.95,fill=WHITE,line=BORDER,radius=True)
add_picture_contain(slide,FIG/'03_funnel.png',8.03,2.7,4.48,2.92)
add_text(slide,'关键观察',8.12,5.58,1.4,0.25,size=11,bold=True,color=TEAL)
add_text(slide,'曝光→播放 62.68%  ·  点击→支付 8.62%\n旅游品类 GMV Top 1，但客单价高、波动也更大',8.12,5.86,4.22,0.48,size=10.5,color=SLATE)
add_footer(slide,5)

# Slide 6 AB
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'A/B 实验：主指标显著，收入指标仍需观察','实验健康度、效应大小和业务风险一起决定是否上线',6)
add_rect(slide,0.62,1.16,7.78,5.63,fill=WHITE,line=BORDER,radius=True)
add_picture_contain(slide,ASSET/'ab_ctr.png',0.8,1.36,7.42,5.15)
# decision cards right
add_text(slide,'实验诊断',8.72,1.22,3.8,0.32,size=15,bold=True,color=SLATE)
add_card(slide,8.72,1.67,3.92,0.93,'SRM p 值','0.655','未见明显分流异常',accent=TEAL,value_size=20)
add_card(slide,8.72,2.78,3.92,0.93,'买家率 Lift','+42.59%',f'p={buyer.p_value:.4f}',accent=BLUE,value_size=20)
add_card(slide,8.72,3.89,3.92,0.93,'RPU Lift','+22.28%',f'p={rpu.p_value:.3f}，未显著',accent=GOLD,value_size=20)
add_rect(slide,8.72,5.05,3.92,1.4,fill=LIGHT_TEAL,line=TEAL,radius=True)
add_text(slide,'决策建议',8.96,5.19,3.4,0.25,size=12,bold=True,color=TEAL)
add_text(slide,'在退款、投诉、留存和延迟护栏正常时，按 10%→30%→50%→100% 灰度；至少覆盖完整周周期。',8.96,5.51,3.38,0.72,size=11.2,color=NAVY)
add_text(slide,'统计原则：不把“方向积极但 p=0.259”包装成确定收入增长。',0.78,6.67,7.7,0.25,size=10.5,bold=True,color=RED)
add_footer(slide,6)

# Slide 7 anomaly
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'异常监控：从总体告警到维度根因','稳健 Z 分数发现异常，点击缺口贡献帮助快速下钻',7)
add_rect(slide,0.62,1.17,8.3,5.62,fill=WHITE,line=BORDER,radius=True)
add_picture_contain(slide,ASSET/'anomaly_root_cause.png',0.78,1.34,7.98,5.18)
add_text(slide,'处置闭环',9.2,1.24,3.3,0.32,size=15,bold=True,color=SLATE)
steps=[('1','发现','2026-02-14 CTR robust Z = -3.41'),('2','下钻','渠道 → 设备 → 品类'),('3','定位','推荐流 × Android × food 缺口 -8.7'),('4','验证','服务端订单、客户端版本、日志链路交叉核验'),('5','处置','修复埋点、回补数据、复盘与监控固化')]
for i,(n,t,d) in enumerate(steps):
    y=1.72+i*0.91
    add_pill(slide,n,9.2,y,0.4,fill=TEAL,color=WHITE,size=9)
    add_text(slide,t,9.78,y-0.01,1.05,0.28,size=12,bold=True,color=NAVY)
    add_text(slide,d,10.85,y-0.01,1.75,0.56,size=9.6,color=SLATE)
    if i<4: connector(slide,9.4,y+0.38,9.4,y+0.82,color=BORDER,width=1.5)
add_rect(slide,9.2,6.24,3.4,0.47,fill=LIGHT_RED,line=LIGHT_RED,radius=True)
add_text(slide,'结论是“疑似埋点故障”，不是业务真实下跌。',9.35,6.32,3.08,0.25,size=10.2,bold=True,color=RED,align=PP_ALIGN.CENTER)
add_footer(slide,7)

# Slide 8 models
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'模型与推荐：离线指标服务于线上决策','时间切分降低未来信息泄漏；推荐要同时看准确性和覆盖率',8)
# left CTR model panel
add_rect(slide,0.62,1.17,5.25,5.62,fill=WHITE,line=BORDER,radius=True)
add_text(slide,'CTR 预测基线',0.92,1.45,2.2,0.32,size=15,bold=True,color=SLATE)
log_auc=float(models.loc[models.model=='logistic_regression','roc_auc'].iloc[0]); tree_auc=float(models.loc[models.model=='decision_tree','roc_auc'].iloc[0])
for i,(name,auc,accent) in enumerate([('Logistic Regression',log_auc,BLUE),('Decision Tree',tree_auc,TEAL)]):
    y=2.05+i*1.14
    add_text(slide,name,0.92,y,2.2,0.27,size=11,bold=True,color=NAVY)
    add_rect(slide,0.92,y+0.36,3.95,0.28,fill='E2E8F0',line='E2E8F0',radius=True)
    add_rect(slide,0.92,y+0.36,3.95*(auc/0.8),0.28,fill=accent,line=accent,radius=True)
    add_text(slide,f'AUC {auc:.4f}',4.15,y-0.01,0.75,0.3,size=11,bold=True,color=accent,align=PP_ALIGN.RIGHT)
add_text(slide,'切分日期',0.92,4.48,1.2,0.24,size=10,color=MUTED)
add_text(slide,str(models.split_date.iloc[0]),2.15,4.44,2.6,0.3,size=13,bold=True,color=NAVY)
add_text(slide,'最高权重特征',0.92,5.03,1.4,0.24,size=10,color=MUTED)
add_text(slide,'watch_ratio',2.15,4.99,2.6,0.3,size=13,bold=True,color=TEAL)
add_text(slide,'AUC 反映排序能力，不代表概率已校准，也不能证明特征具有因果作用。',0.92,5.57,4.6,0.63,size=10.5,color=SLATE,fill=LIGHT,line=LIGHT,radius=True)
# right rec chart
add_rect(slide,6.1,1.17,6.58,5.62,fill=WHITE,line=BORDER,radius=True)
add_picture_contain(slide,ASSET/'recommender_tradeoff.png',6.28,1.35,6.22,4.65)
add_text(slide,'热门榜单：HitRate@10 7.10%，覆盖率仅 2.61%  →  头部挤压风险',6.43,6.03,5.95,0.28,size=10.5,bold=True,color=RED)
add_text(slide,'类目混合召回：覆盖率 21.04%  →  可作为多路召回之一，再由排序融合',6.43,6.34,5.95,0.28,size=10.5,bold=True,color=TEAL)
add_footer(slide,8)

# Slide 9 engineering deliverables
slide=prs.slides.add_slide(blank); set_bg(slide); add_title(slide,'工程化交付：能运行、能验证、能讲清','项目不仅有分析结论，也有招聘方可以直接检查的证据链',9)
add_rect(slide,0.62,1.18,7.45,5.63,fill=WHITE,line=BORDER,radius=True)
add_picture_contain(slide,ROOT/'reports/deliverables/EcomPulse_Excel_Dashboard_Preview.png',0.78,1.39,7.12,5.2)
add_text(slide,'交付物清单',8.35,1.23,3.7,0.35,size=15,bold=True,color=SLATE)
deliverables=[
('01','SQLite 演示库与可配置生成器'),('02','ODS-DWD-DWS-ADS SQL 模型'),('03','12 个复杂 SQL 业务案例'),
('04','3 份已执行 Notebook'),('05','HTML + Streamlit 双看板'),('06','管理 Excel + 项目汇报 PPT'),
('07','pytest + 数据质量 + GitHub Actions'),('08','Docker + 一键构建 + 全套文档')]
for i,(n,t) in enumerate(deliverables):
    y=1.72+i*0.58
    add_pill(slide,n,8.35,y,0.48,fill=LIGHT_TEAL,color=TEAL,size=8.5)
    add_text(slide,t,8.98,y-0.01,3.65,0.36,size=11.2,color=NAVY,valign=MSO_ANCHOR.MIDDLE)
add_rect(slide,8.35,6.36,4.28,0.42,fill=NAVY,line=NAVY,radius=True)
add_text(slide,'5 / 5 自动化测试通过  ·  8 / 8 质量检查通过',8.55,6.43,3.88,0.22,size=10.5,bold=True,color=WHITE,align=PP_ALIGN.CENTER)
add_footer(slide,9)

# Slide 10 resume/interview
slide=prs.slides.add_slide(blank); set_bg(slide,NAVY)
add_text(slide,'把项目讲成一段可信的求职故事',0.65,0.45,10.9,0.5,size=29,bold=True,color=WHITE)
add_text(slide,'30 秒说定位 · 60 秒说闭环 · 5 分钟用证据展开',0.68,1.02,9.0,0.32,size=13,color='94A3B8')
# left story
add_rect(slide,0.65,1.62,5.95,4.78,fill=NAVY2,line='334155',radius=True)
add_text(slide,'面试主线',0.95,1.91,2.0,0.32,size=16,bold=True,color='CCFBF1')
story=[
('业务','短视频电商推荐，需要同时监控经营、评估版本和定位异常'),
('数据','四层数仓统一口径，处理 7.5 万曝光与 13.1 万行为日志'),
('决策','CTR +17.31% 且显著；RPU 未显著，所以只建议灰度'),
('排障','用 MAD + 维度贡献定位 Android 推荐流点击埋点异常'),
('工程','看板、Excel、PPT、测试、CI、Docker 和一键重建')]
for i,(k,v) in enumerate(story):
    y=2.45+i*0.72
    add_pill(slide,k,0.95,y,0.72,fill=TEAL,color=WHITE,size=9.5)
    add_text(slide,v,1.86,y-0.03,4.38,0.5,size=11.4,color=WHITE)
# right resume bullets
add_rect(slide,6.87,1.62,5.82,4.78,fill=WHITE,line=WHITE,radius=True)
add_text(slide,'简历 3 条核心证据',7.18,1.91,3.4,0.32,size=16,bold=True,color=NAVY)
resume=[
'搭建 ODS-DWD-DWS-ADS 分层分析数仓，统一经营与用户行为口径。',
'完成 A/B 样本量、SRM、显著性和置信区间评估，给出灰度上线方案。',
'建立异常检测与维度贡献归因，完成 CTR/推荐基线和工程化交付。']
for i,t in enumerate(resume):
    y=2.5+i*0.94
    add_pill(slide,str(i+1),7.18,y,0.42,fill=LIGHT_TEAL,color=TEAL,size=10)
    add_text(slide,t,7.8,y-0.04,4.48,0.66,size=12,color=NAVY)
add_text(slide,'GitHub 阅读顺序',7.18,5.42,2.0,0.26,size=11,bold=True,color=TEAL)
add_text(slide,'README → 静态看板 → 业务报告 → SQL / Python → 测试与 CI',7.18,5.76,4.85,0.38,size=10.8,color=SLATE)
# truthfulness banner
add_rect(slide,0.65,6.67,12.04,0.48,fill=TEAL,line=TEAL,radius=True)
add_text(slide,'真实性声明：这是独立作品集项目，数据为合成数据；展示方法与能力，不虚构真实公司任职或营收收益。',0.88,6.76,11.58,0.27,size=11.3,bold=True,color=WHITE,align=PP_ALIGN.CENTER)

# Ensure no accidental empty slide placeholders and save
prs.core_properties.title='EcomPulse 企业级短视频电商推荐增长分析平台'
prs.core_properties.subject='数据分析作品集项目汇报'
prs.core_properties.author='Portfolio Project'
prs.core_properties.comments='独立作品集项目；使用合成数据。'
prs.save(OUT)
print(OUT,OUT.stat().st_size,len(prs.slides))
