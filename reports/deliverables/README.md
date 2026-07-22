# 求职交付物

| 文件 | 用途 |
|---|---|
| `EcomPulse_KPI_AB_Analysis.xlsx` | 管理 KPI、A/B、异常、模型、指标字典和质量检查工作簿 |
| `EcomPulse_Excel_Dashboard_Preview.png` | Excel 管理看板预览 |
| `EcomPulse_Project_Presentation.pptx` | 10 页面试项目汇报，可直接修改姓名与 GitHub 地址 |
| `EcomPulse_Project_Presentation.pdf` | PPT 的只读演示版本 |
| `EcomPulse_Presentation_Preview.png` | 全套汇报缩略预览 |

PPT 可通过以下命令重新生成：

```bash
python scripts/build_presentation.py
```

Excel 已作为最终管理交付物固化，数据源来自 `data/exports/` 与 `reports/tables/`。工作簿中的管理看板核心 KPI 使用公式引用明细工作表；刷新分析流水线后，可替换对应明细表并复核公式。

> 数据均为合成数据；交付物用于个人作品集，不代表真实公司的经营结果。
