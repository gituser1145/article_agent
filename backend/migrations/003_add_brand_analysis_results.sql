-- 为 geo_reports 表添加 brand_analysis_results 字段
-- 日期: 2025-11-20

ALTER TABLE geo_reports 
ADD COLUMN brand_analysis_results LONGTEXT COMMENT '品牌分析详情（JSON格式）' AFTER visualization_data;

