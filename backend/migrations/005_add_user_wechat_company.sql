-- 为 geo_users 表添加 wechat_id 和 company_name 字段
-- 日期: 2025-11-29

ALTER TABLE geo_users 
ADD COLUMN wechat_id VARCHAR(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL AFTER phone,
ADD COLUMN company_name VARCHAR(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL AFTER wechat_id;

