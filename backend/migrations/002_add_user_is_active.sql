-- 为 geo_users 表添加 is_active 字段
-- 日期: 2025-11-20

ALTER TABLE geo_users 
ADD COLUMN is_active BOOLEAN DEFAULT TRUE AFTER is_admin;

-- 为已存在的用户设置 is_active = TRUE
UPDATE geo_users SET is_active = TRUE WHERE is_active IS NULL;

