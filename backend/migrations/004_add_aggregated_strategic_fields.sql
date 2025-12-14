-- 为 geo_reports 表添加 aggregated_data 和 strategic_insights 字段
-- 日期: 2025-11-20
-- 用途: 支持新的报告架构（固定计算 + LLM战略洞察）

ALTER TABLE geo_reports 
ADD COLUMN aggregated_data LONGTEXT COMMENT '聚合统计数据（JSON格式）' AFTER brand_analysis_results,
ADD COLUMN strategic_insights LONGTEXT COMMENT '战略洞察（JSON格式）' AFTER aggregated_data;

