# EcomPulse v1.0.0 Release Notes

发布日期：2026-07-11

## 交付范围

- 可复现合成数据生成器与 81.8 MB SQLite 演示库；
- ODS–DWD–DWS–ADS 四层数据模型；
- KPI、漏斗、留存、品类、创作者与用户价值分析；
- A/B 实验样本量、SRM、显著性与上线决策；
- MAD 异常检测与渠道 × 设备 × 品类根因归因；
- CTR 预测和推荐召回离线评估；
- 静态 HTML / Streamlit 看板；
- 3 份已执行 Notebook、12 个 SQL 案例；
- 管理 Excel、10 页 PPT 与 PDF；
- pytest、数据质量、GitHub Actions、Docker 与完整求职文档。

## 本次运行关键结果

- 75,000 次曝光、130,978 条行为日志、594 笔支付订单；
- 净 GMV ¥184,162.72，CTR 9.19%，Click CVR 8.62%；
- Treatment CTR 相对提升 17.31%，p=2.34×10⁻⁷；
- SRM p=0.655，RPU p=0.259（未显著）；
- 2026-02-14 Android 推荐流点击埋点异常；
- 决策树时间外 ROC-AUC 0.7447；
- 8/8 数据质量检查、5/5 单元测试通过。

## 验收记录

- SQLite `PRAGMA integrity_check = ok`；
- 外键检查 0 个异常；
- 12/12 SQL 案例执行并返回结果；
- 3/3 Notebook 无错误且保存执行序号；
- XLSX/PPTX ZIP 结构检查通过；
- PPT 转 PDF 为 10 页，中文字体嵌入；
- Excel 由 LibreOffice 成功打开并导出为 34 页 PDF；
- 所有本地 Markdown 链接解析通过；
- 最大单文件为 81.77 MB，低于 GitHub 100 MB 限制。

> 项目使用合成数据，仅用于个人作品集与教学演示。
