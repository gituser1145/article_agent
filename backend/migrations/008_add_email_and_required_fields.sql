-- 迁移脚本：添加邮箱字段（可选），并将微信号和公司名称改为必填
-- 日期: 2025-01-XX

-- 1. 为现有用户设置默认微信号（如果微信号为空）
UPDATE geo_users
SET wechat_id = CONCAT('wechat_', id)
WHERE wechat_id IS NULL OR wechat_id = '';

-- 2. 为现有用户设置默认公司名称（如果公司名称为空）
UPDATE geo_users
SET company_name = CONCAT('公司_', id)
WHERE company_name IS NULL OR company_name = '';

-- 3. 添加邮箱字段（可选）
ALTER TABLE geo_users
ADD COLUMN email VARCHAR(128) NULL COMMENT '用户邮箱' AFTER company_name;

-- 4. 修改微信号字段为必填
ALTER TABLE geo_users
MODIFY COLUMN wechat_id VARCHAR(64) NOT NULL COMMENT '微信号';

-- 5. 修改公司名称字段为必填
ALTER TABLE geo_users
MODIFY COLUMN company_name VARCHAR(128) NOT NULL COMMENT '公司名称';

-- 6. 为邮箱字段添加索引（可选字段也可以有索引）
ALTER TABLE geo_users
ADD INDEX idx_email (email);

