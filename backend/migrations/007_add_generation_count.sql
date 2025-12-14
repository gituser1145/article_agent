ALTER TABLE geo_users
ADD COLUMN generation_count INT NOT NULL DEFAULT 3 COMMENT '用户剩余生成次数';

