# EcomPulse：企业级短视频电商推荐增长分析平台

> 可复现、可运行、可面试演示的数据分析作品集。覆盖 SQL 数仓、指标体系、用户漏斗、A/B 实验、异常归因、Python 建模、推荐算法、可视化报表、数据质量和工程化交付。

## 核心结果

| 模块 | 已跑出结果 |
|---|---:|
| 数据规模 | 75,000 次曝光、130,978 条行为日志、9,000 用户、600 商品 |
| 经营结果 | 6,893 点击、594 支付订单、净 GMV ¥184,162.72 |
| 核心指标 | CTR 9.19%，Click CVR 8.62% |
| A/B 实验 | Treatment CTR 相对提升 17.31%，p=2.34e-7；SRM p=0.655 |
| 异常监控 | 识别 2026-02-14 CTR 异常，定位 Android 推荐流埋点问题 |
| CTR 模型 | 决策树时间外 ROC-AUC 0.7447 |
| 推荐分析 | 类目热门混合召回覆盖率 21.04%，热门榜单仅 2.61% |
| 质量治理 | 8/8 数据质量检查、5/5 自动化测试通过 |

完整结论见 [`reports/business_analysis_report.md`](reports/business_analysis_report.md)。

## 为什么它比普通 EDA 更像企业项目

1. 从业务目标出发设计北极星指标和指标树；
2. 构造用户、商品、视频内容、曝光、事件和订单数据；
3. 使用 ODS → DWD → DWS → ADS 分层建模统一口径；
4. 完成经营、漏斗、用户、品类、创作者和留存分析；
5. 完成实验样本量、SRM、显著性、置信区间和上线决策；
6. 建立稳健异常检测和渠道 × 设备 × 品类根因拆解；
7. 使用逻辑回归、决策树、Item-CF 和混合召回；
8. 通过配置化、一键构建、pytest、CI、Docker、Excel、PPT 保证可交付。

本项目使用**合成数据**，应作为个人项目/作品集展示，不应虚构为真实任职经历。

## 业务场景

短视频平台通过推荐流、搜索、关注和广告分发本地生活商品视频。用户经历：

`曝光 → 播放 → 点击 → 加购 → 下单 → 支付 → 退款`

项目回答四类问题：

- 流量、转化和 GMV 是否健康？
- 推荐排序 V2 是否值得上线？
- 指标突降是真实业务变化还是埋点故障？
- 哪些用户、品类、内容和商品值得优先运营？

## 架构

```mermaid
flowchart LR
  A[合成数据生成器] --> B[(ODS raw_*)]
  B --> C[DWD 曝光明细宽表]
  C --> D[DWS 日指标/用户价值]
  D --> E[ADS 漏斗/品类/创作者/留存]
  E --> F[HTML + Streamlit + Excel + PPT]
  E --> G[A/B 实验]
  E --> H[异常检测与归因]
  C --> I[CTR 与推荐模型]
  J[数据质量 + pytest + CI] -.治理.-> B
  J -.治理.-> E
```

![项目架构图](docs/assets/architecture.png)

## 数仓分层

| 层级 | 表 | 作用 |
|---|---|---|
| ODS | `raw_users`, `raw_items`, `raw_contents`, `raw_impressions`, `raw_event_log`, `raw_orders` | 原始业务数据 |
| DWD | `dwd_impression_detail` | 用户、内容、商品、实验关联的曝光明细 |
| DWS | `dws_daily_kpi`, `dws_daily_dimension_kpi`, `dws_user_value` | 统一日指标和用户价值 |
| ADS | `ads_funnel_daily`, `ads_category_performance`, `ads_creator_performance`, `ads_new_user_cohort` | 看板与专题应用 |

## 快速运行

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt

PYTHONPATH=src pytest
PYTHONPATH=src python scripts/build_all.py --config configs/config.yaml
streamlit run dashboard/streamlit_app.py -- --db data/sample/ecompulse_demo.db

# 可选：重新生成项目汇报 PPT
python scripts/build_presentation.py
```

无需运行服务也可直接打开 [`dashboard/static_dashboard.html`](dashboard/static_dashboard.html)。

## 项目目录

```text
configs/                 参数配置
data/sample/             演示数据库与 10k 样例
dashboard/              Streamlit 与独立 HTML 看板
docs/                    业务、架构、指标、学习、面试文档
notebooks/               已执行 Notebook
reports/                 报告、图表、结果表、Excel、PPT
sql/                     分层建模与复杂 SQL 案例
src/ecompulse/           Python 生产代码
tests/                   单元测试
scripts/build_all.py     一键构建入口
.github/workflows/ci.yml GitHub Actions
```

## 岗位要求映射

| 招聘要求 | 项目证据 |
|---|---|
| SQL、窗口函数、多表关联 | `sql/`、四层数仓、SQL 案例集 |
| 指标体系与报表 | 指标字典、HTML/Streamlit、Excel |
| 用户行为与视频流量 | 事件日志、观看指标、漏斗与路径 |
| A/B 实验 | 样本量、SRM、比例检验、Welch t、CI |
| 埋点与异常归因 | MAD 检测、点击缺口贡献表 |
| pandas/numpy/matplotlib | 完整 Python 流水线和图表 |
| 逻辑回归、决策树、协同过滤 | CTR 模型、Item-CF、混合召回 |
| PPT/Excel 与业务建议 | `reports/deliverables/` |
| 工程化 | 配置化、测试、CI、Docker、一键重建 |

详细映射：[`docs/00_job_skill_mapping.md`](docs/00_job_skill_mapping.md)。

## 简历参考写法

> **EcomPulse 短视频电商推荐增长分析平台｜个人项目**  
> 基于 Python、SQL 与 SQLite 构建 ODS-DWD-DWS-ADS 分层模型，处理 7.5 万曝光及 13 万行为日志；搭建曝光—支付指标体系、实验分析和异常归因；识别 Treatment CTR +17.31%（p<0.001），定位 Android 推荐流埋点问题；交付 Streamlit/HTML 看板、Excel、PPT、自动化测试与 CI。

完整简历和面试话术：[`docs/07_resume_interview_pack.md`](docs/07_resume_interview_pack.md)。

## 主要交付物

- [业务分析报告](reports/business_analysis_report.md)
- [独立 HTML 看板](dashboard/static_dashboard.html)
- [KPI 与 A/B 分析 Excel](reports/deliverables/EcomPulse_KPI_AB_Analysis.xlsx)
- [项目汇报 PPT](reports/deliverables/EcomPulse_Project_Presentation.pptx)
- [项目汇报 PDF](reports/deliverables/EcomPulse_Project_Presentation.pdf)
- [求职交付物说明](reports/deliverables/README.md)
- [14 天学习路线](docs/06_learning_roadmap.md)
- [GitHub 发布指南](docs/08_github_publishing.md)

## 真实性声明

数据由 `generator.py` 按固定随机种子生成，并注入实验增益和埋点异常。面试时应坦诚说明这是独立作品集项目，重点讲清业务假设、口径、检验、限制和生产化方案。
