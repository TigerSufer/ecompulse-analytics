# 指标字典

| 指标 | 公式 | 用途 |
|---|---|---|
| Impressions | `COUNT(*)` | 流量规模 |
| Exposure UV | `COUNT(DISTINCT user_id)` | 覆盖规模 |
| Play Rate | `plays / impressions` | 内容首屏吸引力 |
| CTR | `clicks / impressions` | 推荐点击效率 |
| Click-to-Cart | `add_carts / clicks` | 购买意向 |
| Click CVR | `paid_orders / clicks` | 点击后变现效率 |
| Impression CVR | `paid_orders / impressions` | 全链路转化 |
| Gross GMV | `SUM(gross_amount)` | 支付规模 |
| Net GMV | `gross_gmv - refund_amount` | 北极星指标 |
| AOV | `net_gmv / paid_orders` | 客单价 |
| RPU | `net_gmv / exposure_uv` | 流量用户价值 |
| Refund Rate | `refund_orders / paid_orders` | 质量护栏 |
| Avg Watch Ratio | `AVG(watch_seconds/duration)` | 内容质量 |

A/B 主指标为 CTR，关键业务指标为用户点击率、买家率、RPU，护栏包括 CVR、退款和观看质量。分母为 0 时返回 NULL；指标变更需记录版本、生效日期和影响范围。
