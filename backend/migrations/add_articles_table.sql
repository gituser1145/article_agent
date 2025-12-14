-- =====================================================
-- 添加文章表（geo_articles）
-- 说明: 为文章智能体功能添加新表，不影响现有数据
-- 执行方法: mysql -u root -p your_database_name < migrations/add_articles_table.sql
-- =====================================================

SET NAMES utf8mb4;

-- 检查表是否已存在，如果存在则跳过
SET @table_exists = (
    SELECT COUNT(*) 
    FROM information_schema.tables 
    WHERE table_schema = DATABASE() 
    AND table_name = 'geo_articles'
);

-- 如果表不存在，则创建
SET @sql = IF(@table_exists = 0,
    'CREATE TABLE `geo_articles` (
      `id` int(11) NOT NULL AUTO_INCREMENT,
      `user_id` int(11) DEFAULT NULL COMMENT ''用户ID（可选，支持匿名生成）'',
      `topic` varchar(512) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT ''文章主题'',
      `keywords` text COLLATE utf8mb4_unicode_ci COMMENT ''关键词（逗号分隔）'',
      `brand_name` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT ''品牌名称'',
      `outline` longtext COLLATE utf8mb4_unicode_ci COMMENT ''文章大纲'',
      `article_content` longtext COLLATE utf8mb4_unicode_ci COMMENT ''文章内容（初稿）'',
      `final_article` longtext COLLATE utf8mb4_unicode_ci NOT NULL COMMENT ''最终文章'',
      `knowledge_bases` text COLLATE utf8mb4_unicode_ci COMMENT ''知识库ID列表（JSON数组）'',
      `images` text COLLATE utf8mb4_unicode_ci COMMENT ''图片ID列表（JSON数组）'',
      `deep_thinking` tinyint(1) DEFAULT ''0'' COMMENT ''深度思考模式（0=快速模式，1=深度思考）'',
      `ranking_mode` tinyint(1) DEFAULT ''0'' COMMENT ''榜单模式（0=正常模式，1=榜单模式）'',
      `article_length` int(11) DEFAULT ''0'' COMMENT ''文章字数'',
      `created_at` datetime DEFAULT NULL COMMENT ''创建时间'',
      `updated_at` datetime DEFAULT NULL COMMENT ''更新时间'',
      PRIMARY KEY (`id`),
      KEY `ix_geo_articles_user_id` (`user_id`),
      KEY `ix_geo_articles_topic` (`topic`(255)),
      KEY `ix_geo_articles_created_at` (`created_at`),
      CONSTRAINT `fk_articles_user` FOREIGN KEY (`user_id`) REFERENCES `geo_users` (`id`) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=''文章智能体生成的文章表'';',
    'SELECT ''表 geo_articles 已存在，跳过创建'' AS message;'
);

PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SELECT '✅ 文章表（geo_articles）创建完成！' AS result;

