# GitHub 发布指南

## 1. 发布前检查

在项目根目录执行：

```bash
PYTHONPATH=src pytest -q
python -m compileall src scripts dashboard
```

确认：

- `data/sample/ecompulse_demo.db` 小于 GitHub 单文件 100 MB 限制；
- 不提交 `.venv/`、缓存、临时数据库 WAL 文件和密钥；
- README 中所有相对链接可打开；
- Excel、PPT、HTML 看板可正常查看；
- 数据真实性声明保留。

## 2. 初始化仓库

```bash
git init
git branch -M main
git add .
git commit -m "feat: add reproducible enterprise analytics portfolio"
```

在 GitHub 创建空仓库，例如 `ecompulse-analytics`，然后：

```bash
git remote add origin git@github.com:<你的用户名>/ecompulse-analytics.git
git push -u origin main
```

使用 HTTPS 时：

```bash
git remote add origin https://github.com/<你的用户名>/ecompulse-analytics.git
git push -u origin main
```

## 3. 推荐仓库信息

**Description**

> Enterprise-grade short-video e-commerce analytics portfolio: SQL warehouse, KPI system, funnel, A/B testing, anomaly RCA, CTR/recommender models, dashboard, Excel, PPT and CI.

**Topics**

`data-analysis`, `sql`, `python`, `ab-testing`, `analytics-engineering`, `data-warehouse`, `recommendation-system`, `streamlit`, `portfolio-project`

## 4. 推荐提交历史

不要把所有开发过程伪装成团队历史。可以保持一次完整初始提交，之后用真实学习和改进形成提交：

```text
feat: add warehouse models and metric layer
feat: add ab test diagnostics and decision report
feat: add anomaly root-cause analysis
feat: add ctr and recommender baselines
feat: add dashboard, excel and presentation deliverables
test: add data quality and pipeline tests
docs: add learning and interview guides
```

## 5. GitHub 页面展示建议

仓库首页阅读顺序：

1. 项目一句话定位；
2. 核心结果表；
3. 看板截图或架构图；
4. 业务问题；
5. 技术架构；
6. 快速运行；
7. 目录结构；
8. 岗位技能映射；
9. 简历参考；
10. 真实性声明。

可以在 README 顶部添加你实际跑通后的 CI badge。不要添加无法验证或并未部署的 badge。

## 6. GitHub Pages（可选）

本项目的 `dashboard/static_dashboard.html` 不依赖后端。可新建 `docs-site/` 或 `gh-pages` 分支发布，也可以将 HTML 改名为 `index.html`。

最简单的做法：

```bash
mkdir -p docs-site
cp dashboard/static_dashboard.html docs-site/index.html
```

在仓库 Settings → Pages 中选择从 `main` 的 `/docs-site` 发布。

## 7. 大文件策略

当前演示数据库控制在 100 MB 以下，可直接提交。为了让招聘方更快 clone，也可以只提交压缩样例与构建脚本，并在 Release 放完整数据库。

清理临时文件：

```bash
find . -name "*.db-wal" -o -name "*.db-shm"
find . -type d -name "__pycache__" -prune -exec rm -rf {} +
rm -rf .pytest_cache
```

若未来文件超过限制，可使用 Git LFS，但招聘作品集更推荐提供“小样例 + 一键重建”。

## 8. 干净环境复验

发布前模拟招聘方操作：

```bash
cd ..
git clone <仓库地址> ecompulse-clean
cd ecompulse-clean
python -m venv .venv
source .venv/bin/activate   # Windows 使用 .venv\Scripts\activate
pip install -r requirements.txt
PYTHONPATH=src pytest -q
```

然后打开：

- `README.md`
- `dashboard/static_dashboard.html`
- `reports/business_analysis_report.md`
- `reports/deliverables/EcomPulse_Project_Presentation.pptx`

## 9. 面试时如何发链接

简历中建议写：

> GitHub：`github.com/<用户名>/ecompulse-analytics`（含可运行代码、SQL、看板、Excel、PPT 与测试）

邮件或聊天中可写：

> 这是我独立完成的分析工程作品集，数据为可复现的合成数据。README 中有 3 分钟浏览路径，重点案例是 A/B 决策和异常根因定位。

## 10. 安全与真实性

- 不提交真实账号、Token、Cookie、客户数据或公司内部文档；
- 不使用 BOSS 招聘公司的 Logo、内部数据或名称暗示合作关系；
- 不把合成效果包装成真实营收收益；
- 保留 LICENSE 和数据声明；
- 面试中对不懂的部分坦诚，优先展示可解释、可修改、可复现。
