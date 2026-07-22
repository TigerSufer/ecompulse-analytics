# EcomPulse 项目交付目录

## 3 分钟浏览路径

1. `README.md`：业务场景、结果、架构和运行方法；
2. `dashboard/static_dashboard.html`：无需部署的经营看板；
3. `reports/business_analysis_report.md`：管理结论与行动建议；
4. `reports/deliverables/EcomPulse_Project_Presentation.pdf`：10 页汇报；
5. `docs/07_resume_interview_pack.md`：简历和面试答辩；
6. `sql/sql_cases/` 与 `src/ecompulse/`：SQL/Python 实现证据；
7. `tests/` 与 `.github/workflows/ci.yml`：工程质量证据。

## 完整模块

- **业务与指标**：`docs/01_business_context.md`、`docs/04_metric_dictionary.md`
- **数据架构**：`sql/00_warehouse_models.sql`、`src/ecompulse/warehouse.py`
- **SQL 案例**：`sql/sql_cases/`
- **实验分析**：`src/ecompulse/ab_testing.py`、`sql/03_ab_test.sql`
- **异常归因**：`src/ecompulse/anomaly.py`、`sql/04_anomaly_root_cause.sql`
- **模型与推荐**：`src/ecompulse/modeling.py`、`src/ecompulse/recommender.py`
- **可视化**：`dashboard/`、`reports/figures/`
- **求职交付**：`reports/deliverables/`
- **学习路线**：`docs/06_learning_roadmap.md`
- **真实性边界**：`docs/09_project_truthfulness.md`
