# 企业数据分析 SQL 案例集

这些 SQL 基于 `data/sample/ecompulse_demo.db`，全部使用 SQLite 兼容语法，并已在演示数据库执行验证。每个案例都对应常见面试题或企业分析任务。

| 编号 | 文件 | 能力点 | 业务问题 |
|---:|---|---|---|
| 01 | `01_daily_category_topn.sql` | `ROW_NUMBER`、分组排名 | 每日 GMV Top 3 品类是谁？ |
| 02 | `02_rolling_7d_kpi.sql` | 窗口聚合、滚动口径 | 7 日 GMV、CTR、CVR 如何变化？ |
| 03 | `03_cohort_retention.sql` | cohort、条件聚合 | 新用户 D1/D7/D14 留存是多少？ |
| 04 | `04_event_path_lag_lead.sql` | `LAG/LEAD`、事件序列 | 用户从什么事件流向什么事件？ |
| 05 | `05_consecutive_active_days.sql` | gaps-and-islands | 谁的连续活跃天数最长？ |
| 06 | `06_rfm_segmentation.sql` | RFM、`NTILE` | 如何识别高价值和流失风险用户？ |
| 07 | `07_creator_pareto.sql` | 累计窗口、帕累托 | 多少创作者贡献了 80% GMV？ |
| 08 | `08_experiment_balance.sql` | 实验分流、基线平衡 | Control/Treatment 是否均衡？ |
| 09 | `09_funnel_dropoff.sql` | 漏斗、`LAG` | 最大流失发生在哪一步？ |
| 10 | `10_anomaly_contribution.sql` | 动态基线、贡献拆解 | 哪个维度组合导致 CTR 异常？ |
| 11 | `11_first_purchase_attribution.sql` | 首次事件归因 | 首购用户来自哪些渠道？ |
| 12 | `12_session_conversion.sql` | 会话聚合、条件统计 | 哪类会话最容易转化？ |

## 运行方法

```bash
sqlite3 data/sample/ecompulse_demo.db < sql/sql_cases/01_daily_category_topn.sql
```

或在 Python 中：

```python
import sqlite3
from pathlib import Path

con = sqlite3.connect("data/sample/ecompulse_demo.db")
sql = Path("sql/sql_cases/01_daily_category_topn.sql").read_text()
rows = con.execute(sql).fetchmany(10)
print(rows)
```

## 面试表达框架

解释每段 SQL 时按以下顺序：

1. **业务问题**：最终要支持什么决策；
2. **分析粒度**：一行代表用户、会话、天还是品类；
3. **口径**：分子、分母、过滤和去重；
4. **实现**：为什么用这个窗口函数或 CTE；
5. **校验**：如何与总表对账、处理空值和重复；
6. **性能**：真实大数据环境如何分区、建索引或预聚合。
