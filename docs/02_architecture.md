# 技术架构

![架构图](assets/architecture.png)

## 分层原则

- **ODS：** 原样保存数据源，不嵌入业务口径。
- **DWD：** 清洗、关联维表，形成最细粒度曝光宽表。
- **DWS：** 按日、用户等高复用粒度聚合。
- **ADS：** 面向漏斗、品类、创作者和留存应用。

## 为什么用 SQLite

作品集需要下载即跑。SQLite 无需数据库服务，同时支持事务、索引、CTE 和窗口函数。生产可迁移到 PostgreSQL、Hive/Spark SQL、ClickHouse 或湖仓。

## 治理

固定随机种子、YAML 配置、一键构建、8 项数据质量检查、pytest、GitHub Actions、Docker。生产扩展可加入 dbt、Airflow、Kafka/Flink、实时告警和特征平台。
