-- 数据库字段升级：TEXT -> LONGTEXT
-- 原因：GEO-STREAM完整数据超过TEXT的64KB限制
-- 日期：2025-11-15

USE geo_studio;

-- 修改 geo_reports 表的字段类型
ALTER TABLE geo_reports 
    MODIFY COLUMN report_content LONGTEXT COMMENT 'Markdown格式的报告内容',
    MODIFY COLUMN visualization_data LONGTEXT COMMENT 'JSON格式的可视化数据',
    MODIFY COLUMN brand_analysis_results LONGTEXT COMMENT 'JSON格式的品牌分析结果';

-- 验证修改
DESCRIBE geo_reports;

-- 显示字段信息
SELECT 
    COLUMN_NAME, 
    DATA_TYPE, 
    CHARACTER_MAXIMUM_LENGTH,
    COLUMN_COMMENT
FROM 
    INFORMATION_SCHEMA.COLUMNS
WHERE 
    TABLE_SCHEMA = 'geo_studio' 
    AND TABLE_NAME = 'geo_reports'
    AND COLUMN_NAME IN ('report_content', 'visualization_data', 'brand_analysis_results');

