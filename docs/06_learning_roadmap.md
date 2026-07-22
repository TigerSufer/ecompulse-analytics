# EcomPulse 14 天学习与复现路线

> 目标不是“背项目”，而是能独立解释业务问题、指标口径、SQL、统计结论、工程取舍和项目边界。每天建议投入 2–4 小时；所有练习都基于本仓库，可直接运行。

## 开始前：你最终要达到的状态

完成后，你应能在不看稿的情况下回答：

1. 为什么北极星指标选净 GMV，而不是单独看 CTR？
2. 从曝光到支付的每层漏斗如何定义，为什么不能混用事件数和用户数？
3. Treatment 的 CTR 提升为什么可以认为显著，为什么 RPU 暂时不能下结论？
4. 2026-02-14 的 CTR 下跌如何从总体下钻到 Android 推荐流埋点？
5. 为什么推荐模型不能只看 HitRate，还要看覆盖率、多样性和线上护栏？
6. 这个项目离真实生产环境还差什么？

## 第 1 天：读懂业务与项目全貌

**学习材料**

- `docs/01_business_context.md`
- `docs/02_architecture.md`
- `README.md`

**动手任务**

- 画出“曝光 → 播放 → 点击 → 加购 → 下单 → 支付 → 退款”链路；
- 写出平台、商家、创作者、用户四方各自关心的指标；
- 用 60 秒复述项目背景，不讲技术细节。

**验收标准**

你能说明：CTR 上升不一定带来 GMV 上升；净 GMV 同时受流量、转化、客单价和退款影响。

## 第 2 天：指标体系与口径治理

**学习材料**

- `docs/04_metric_dictionary.md`
- `sql/01_kpi_queries.sql`

**动手任务**

- 手算 CTR、Click CVR、Impression CVR、AOV、退款率；
- 找出哪些指标分母可能为 0；
- 为“支付买家数”写出粒度、过滤条件、去重键和刷新周期。

**进阶练习**

新增“千次曝光净 GMV（RPM）”指标，并回答它比 CTR 多反映了什么。

## 第 3 天：熟悉原始数据与数据质量

**学习材料**

- `docs/03_data_dictionary.md`
- `src/ecompulse/generator.py`
- `reports/tables/data_quality_checks.csv`

**动手任务**

在 SQLite 中执行：

```sql
SELECT COUNT(*) FROM raw_impressions;
SELECT event_type, COUNT(*) FROM raw_event_log GROUP BY event_type;
SELECT MIN(event_date), MAX(event_date) FROM raw_impressions;
```

解释主键、外键、事件时间、业务时间、退款金额和净 GMV 字段。

**验收标准**

能列出至少 5 类质量检查：唯一性、完整性、参照完整性、范围、跨表对账、时效性。

## 第 4 天：ODS–DWD–DWS–ADS 分层数仓

**学习材料**

- `sql/00_warehouse_models.sql`
- `src/ecompulse/warehouse.py`

**动手任务**

- 解释每一层的职责和下游消费者；
- 找出 DWD 宽表里来自用户、商品、内容三张维表的字段；
- 回答为什么不让所有看板直接查询原始日志。

**验收标准**

能讲清“明细可追溯、汇总统一口径、应用层面向场景”的分层价值。

## 第 5 天：SQL 窗口函数与业务案例

**学习材料**

- `sql/sql_cases/README.md`
- `sql/sql_cases/*.sql`

**动手任务**

至少独立重写以下 4 题：

- 品类日榜 Top N；
- 7 日滚动指标；
- 新用户 cohort 留存；
- 连续活跃天数。

**面试重点**

说明 `ROW_NUMBER()`、`LAG()`、累计窗口和普通 `GROUP BY` 的区别。

## 第 6 天：漏斗、路径与用户分层

**学习材料**

- `sql/02_funnel_and_path.sql`
- `notebooks/01_business_overview.ipynb`

**动手任务**

- 找出漏斗最大流失环节；
- 按渠道、设备、品类拆分 CTR 和支付转化；
- 检查事件路径是否存在“支付早于下单”等异常顺序。

**进阶练习**

设计新用户、活跃非购买、低活跃、高价值四类运营策略。

## 第 7 天：Python 分析流水线

**学习材料**

- `src/ecompulse/metrics.py`
- `src/ecompulse/reporting.py`
- `scripts/build_all.py`

**动手任务**

- 跟踪一个指标如何从数据库变成 CSV、图表和报告；
- 修改配置中的随机种子或数据量，重跑一遍；
- 解释为什么业务逻辑放在模块中，而不是全部塞进 Notebook。

**验收标准**

能说明配置化、函数化、日志、异常处理和可重复构建的意义。

## 第 8 天：A/B 实验基础与样本量

**学习材料**

- `src/ecompulse/ab_testing.py`
- `sql/03_ab_test.sql`
- `notebooks/02_ab_test_and_anomaly.ipynb`

**动手任务**

- 写出原假设和备择假设；
- 解释显著性水平、统计功效、MDE；
- 复算 8% 相对 CTR MDE 所需每组约 26,282 次曝光。

**验收标准**

不会把“p 值很小”解释成“Treatment 获胜概率很高”。

## 第 9 天：实验诊断与上线决策

**动手任务**

逐项解释：

- SRM p=0.655 为什么是好信号；
- CTR +17.31%、95% CI [0.947%, 2.106%] 表示什么；
- RPU +22.28% 但 p=0.259 为什么不能宣称收入显著提升；
- 为什么需要灰度、护栏指标和完整周周期。

**进阶练习**

补充多重检验、序贯检验、CUPED 或分层随机化方案。

## 第 10 天：异常检测与根因归因

**学习材料**

- `src/ecompulse/anomaly.py`
- `sql/04_anomaly_root_cause.sql`
- `reports/tables/anomaly_root_cause.csv`

**动手任务**

- 解释为什么选滚动中位数和 MAD，而不是只用均值 ± 3σ；
- 从总体 → 渠道 → 设备 → 品类复现 2026-02-14 下钻；
- 区分真实业务波动、客户端埋点故障和数据延迟。

**验收标准**

能给出完整处置闭环：发现、确认、归因、影响评估、修复、回补、复盘。

## 第 11 天：CTR 模型

**学习材料**

- `src/ecompulse/modeling.py`
- `notebooks/03_modeling_and_recommendation.ipynb`

**动手任务**

- 解释为什么按时间切分而非随机切分；
- 比较逻辑回归与决策树的可解释性、非线性能力和过拟合风险；
- 解释 AUC 0.7447 的业务含义以及它不代表什么。

**进阶练习**

增加 PR-AUC、校准曲线、分桶 lift 和阈值成本分析。

## 第 12 天：推荐系统离线评估

**学习材料**

- `src/ecompulse/recommender.py`
- `reports/tables/recommender_metrics.csv`

**动手任务**

- 解释 leave-one-out 评估；
- 对比热门榜单和类目混合召回；
- 说明热门榜单 HitRate 较高但覆盖率仅 2.61% 的风险；
- 给出线上 A/B 的主指标、护栏和分层指标。

**验收标准**

能说明离线指标改善不等于线上收入一定改善。

## 第 13 天：看板、Excel 与业务汇报

**学习材料**

- `dashboard/static_dashboard.html`
- `reports/deliverables/EcomPulse_KPI_AB_Analysis.xlsx`
- `reports/deliverables/EcomPulse_Project_Presentation.pptx`

**动手任务**

- 5 分钟讲完整套 PPT；
- 每张图都用“现象 → 原因 → 动作 → 风险”表达；
- 打开 Excel，说明看板公式如何引用明细表；
- 用静态 HTML 演示无需部署的版本。

## 第 14 天：GitHub、简历与模拟面试

**学习材料**

- `docs/07_resume_interview_pack.md`
- `docs/08_github_publishing.md`
- `docs/09_project_truthfulness.md`

**动手任务**

- 建 GitHub 仓库并完成首次提交；
- 录制 3–5 分钟屏幕演示；
- 分别准备 30 秒、60 秒、5 分钟版本；
- 找人追问“为什么、怎么算、有什么局限”，直到不依赖背稿。

## 最终自测清单

- [ ] 能从业务目标推导指标树，而不是只报数字；
- [ ] 能现场写出一个窗口函数和一个漏斗 SQL；
- [ ] 能解释实验假设、SRM、CI、p 值、MDE 和护栏；
- [ ] 能复现异常归因路径；
- [ ] 能说明模型的训练切分、特征、指标、局限和上线验证；
- [ ] 能演示看板、Excel、PPT、测试和 CI；
- [ ] 能明确说明数据为合成数据、项目为个人作品集；
- [ ] 能回答“真实生产环境还需要补什么”。

## 继续升级的 8 个方向

1. 将 SQLite 替换为 PostgreSQL/ClickHouse；
2. 使用 dbt 管理模型、测试和文档；
3. 使用 Airflow/Dagster 编排日批任务；
4. 引入 Kafka + Flink 做实时指标；
5. 使用 Great Expectations 做质量规则；
6. 用 FastAPI 提供指标与推荐服务；
7. 增加因果推断、CUPED、异质性实验分析；
8. 接入云部署、监控告警、权限与数据血缘。
