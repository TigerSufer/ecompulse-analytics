# 数据字典

| 表 | 粒度 | 核心字段/用途 |
|---|---|---|
| `raw_users` | 用户 | 城市、年龄、设备、会员、兴趣、价格敏感度 |
| `raw_items` | 商品 | 商家、品类、价格、折扣、质量、佣金 |
| `raw_contents` | 视频 | 创作者、商品、时长、内容质量、发布时间 |
| `raw_impressions` | 单次曝光 | 时间、用户、内容、商品、渠道、设备、位置、实验、漏斗标识、金额 |
| `raw_event_log` | 单事件 | impression/play/click/add_cart/order/pay/refund，支持路径分析 |
| `raw_orders` | 订单 | 数量、支付、退款、净 GMV、实验组 |
| `dwd_impression_detail` | 曝光 | 用户/商品/内容关联后的明细宽表 |
| `dws_daily_kpi` | 日期 | 日经营指标统一口径 |
| `dws_daily_dimension_kpi` | 日×渠道×设备×品类×实验 | 看板和异常下钻 |
| `dws_user_value` | 用户 | 活跃、点击、订单、GMV、用户分群 |
| `ads_funnel_daily` | 日×阶段 | 漏斗看板 |
| `ads_category_performance` | 品类 | CTR、CVR、GMV、AOV 与排名 |
| `ads_creator_performance` | 创作者 | 内容与商业效率 |
| `ads_new_user_cohort` | 首活日 | D1/D7/D14 留存 |

口径注意：`net_gmv` 已扣退款；实验只分析 `experiment_phase='post'`；按用户分组，禁止跨组；真实生产需额外定义归因窗口、跨端身份和退款成熟期。
