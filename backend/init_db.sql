-- =====================================================
-- GEO Studio 数据库初始化脚本
-- 说明: 创建所有必需的表和初始配置
-- =====================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- 1. 创建用户表
-- =====================================================
DROP TABLE IF EXISTS `geo_users`;
CREATE TABLE `geo_users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `wechat_id` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '微信号',
  `company_name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '公司名称',
  `email` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '用户邮箱',
  `password_hash` varchar(256) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_admin` tinyint(1) DEFAULT '0',
  `is_active` tinyint(1) DEFAULT '1',
  `generation_count` int(11) NOT NULL DEFAULT '3' COMMENT '用户生成次数，默认3次',
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_geo_users_username` (`username`),
  UNIQUE KEY `ix_geo_users_phone` (`phone`),
  KEY `idx_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. 创建主任务表
-- =====================================================
DROP TABLE IF EXISTS `geo_main_tasks`;
CREATE TABLE `geo_main_tasks` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `task_id` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `user_id` int(11) NOT NULL,
  `task_type` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT 'brand_analysis',
  `keyword` varchar(256) COLLATE utf8mb4_unicode_ci NOT NULL,
  `keyword_category` varchar(256) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '通用',
  `my_brand` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `competitor_brands` text COLLATE utf8mb4_unicode_ci COMMENT 'JSON数组',
  `questions` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'JSON数组',
  `selected_models` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'JSON数组',
  `total_subtasks` int(11) DEFAULT '0',
  `completed_subtasks` int(11) DEFAULT '0',
  `failed_subtasks` int(11) DEFAULT '0',
  `status` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT 'pending',
  `progress` int(11) DEFAULT '0',
  `error_message` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime DEFAULT NULL,
  `started_at` datetime DEFAULT NULL,
  `completed_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_geo_main_tasks_task_id` (`task_id`),
  KEY `ix_geo_main_tasks_user_id` (`user_id`),
  KEY `ix_geo_main_tasks_status` (`status`),
  KEY `ix_geo_main_tasks_created_at` (`created_at`),
  CONSTRAINT `fk_main_tasks_user` FOREIGN KEY (`user_id`) REFERENCES `geo_users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. 创建子任务表
-- =====================================================
DROP TABLE IF EXISTS `geo_sub_tasks`;
CREATE TABLE `geo_sub_tasks` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `subtask_id` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `main_task_id` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `task_type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `question` text COLLATE utf8mb4_unicode_ci,
  `question_index` int(11) DEFAULT NULL,
  `model_name` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `result` longtext COLLATE utf8mb4_unicode_ci COMMENT 'JSON格式',
  `status` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT 'pending',
  `retry_count` int(11) DEFAULT '0',
  `error_message` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime DEFAULT NULL,
  `started_at` datetime DEFAULT NULL,
  `completed_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_geo_sub_tasks_subtask_id` (`subtask_id`),
  KEY `ix_geo_sub_tasks_main_task_id` (`main_task_id`),
  KEY `ix_geo_sub_tasks_task_type` (`task_type`),
  KEY `ix_geo_sub_tasks_status` (`status`),
  KEY `idx_type_status` (`task_type`,`status`),
  KEY `idx_main_question` (`main_task_id`,`question_index`),
  KEY `idx_pending_analysis` (`status`,`task_type`),
  CONSTRAINT `fk_sub_tasks_main_task` FOREIGN KEY (`main_task_id`) REFERENCES `geo_main_tasks` (`task_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. 创建报告表
-- =====================================================
DROP TABLE IF EXISTS `geo_reports`;
CREATE TABLE `geo_reports` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `task_id` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `user_id` int(11) NOT NULL,
  `report_content` longtext COLLATE utf8mb4_unicode_ci COMMENT 'Markdown格式',
  `visualization_data` longtext COLLATE utf8mb4_unicode_ci COMMENT 'JSON格式',
  `brand_analysis_results` longtext COLLATE utf8mb4_unicode_ci COMMENT 'JSON格式',
  `aggregated_data` longtext COLLATE utf8mb4_unicode_ci COMMENT 'JSON格式',
  `strategic_insights` longtext COLLATE utf8mb4_unicode_ci COMMENT 'JSON格式',
  `report_title` varchar(256) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `report_type` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT 'geo_stream',
  `view_count` int(11) DEFAULT '0',
  `download_count` int(11) DEFAULT '0',
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_geo_reports_task_id` (`task_id`),
  KEY `ix_geo_reports_user_id` (`user_id`),
  KEY `ix_geo_reports_created_at` (`created_at`),
  CONSTRAINT `fk_reports_task` FOREIGN KEY (`task_id`) REFERENCES `geo_main_tasks` (`task_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_reports_user` FOREIGN KEY (`user_id`) REFERENCES `geo_users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 创建文章表（文章智能体）
-- =====================================================
DROP TABLE IF EXISTS `geo_articles`;
CREATE TABLE `geo_articles` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL COMMENT '用户ID（可选，支持匿名生成）',
  `topic` varchar(512) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '文章主题',
  `keywords` text COLLATE utf8mb4_unicode_ci COMMENT '关键词（逗号分隔）',
  `brand_name` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '品牌名称',
  `outline` longtext COLLATE utf8mb4_unicode_ci COMMENT '文章大纲',
  `article_content` longtext COLLATE utf8mb4_unicode_ci COMMENT '文章内容（初稿）',
  `final_article` longtext COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '最终文章',
  `knowledge_bases` text COLLATE utf8mb4_unicode_ci COMMENT '知识库ID列表（JSON数组）',
  `images` text COLLATE utf8mb4_unicode_ci COMMENT '图片ID列表（JSON数组）',
  `deep_thinking` tinyint(1) DEFAULT '0' COMMENT '深度思考模式（0=快速模式，1=深度思考）',
  `ranking_mode` tinyint(1) DEFAULT '0' COMMENT '榜单模式（0=正常模式，1=榜单模式）',
  `article_length` int(11) DEFAULT '0' COMMENT '文章字数',
  `keyword_count` int(11) DEFAULT '0' COMMENT '关键词在文章中出现的总次数',
  `created_at` datetime DEFAULT NULL COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `ix_geo_articles_user_id` (`user_id`),
  KEY `ix_geo_articles_topic` (`topic`(255)),
  KEY `ix_geo_articles_created_at` (`created_at`),
  CONSTRAINT `fk_articles_user` FOREIGN KEY (`user_id`) REFERENCES `geo_users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文章智能体生成的文章表';

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE geo_category_source_distributions (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '唯一标识符',
    category VARCHAR(255) COMMENT '分类',
    source_distribution longtext COLLATE utf8mb4_unicode_ci COMMENT '来源分布',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='信源分布表';

INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('通用', '[{"name": "行业垂直信源", "value": {"Kimi": 522, "元宝": 405, "DeepSeek": 367, "通义千问": 342, "豆包": 185}}, {"name": "微信公众号", "value": {"Kimi": 306}}, {"name": "搜狐网", "value": {"Kimi": 174, "DeepSeek": 162, "通义千问": 118, "元宝": 65, "豆包": 60}}, {"name": "网易", "value": {"通义千问": 163, "元宝": 120, "Kimi": 44}}, {"name": "百家号", "value": {"元宝": 138}}, {"name": "知乎", "value": {"通义千问": 84, "元宝": 30}}, {"name": "腾讯网", "value": {"元宝": 82}}, {"name": "抖音", "value": {"豆包": 73, "通义千问": 61}}, {"name": "哔哩哔哩 (Bilibili)", "value": {"通义千问": 67}}, {"name": "今日头条", "value": {"通义千问": 67, "元宝": 43}}, {"name": "360doc", "value": {"Kimi": 60}}, {"name": "百度百科", "value": {"DeepSeek": 54, "元宝": 26}}, {"name": "官网/官号", "value": {"DeepSeek": 31}}, {"name": "新浪网", "value": {"Kimi": 30}}, {"name": "神马搜索", "value": {"通义千问": 28}}, {"name": "澎湃新闻", "value": {"元宝": 24}}, {"name": "人民网", "value": {"元宝": 8, "DeepSeek": 3, "豆包": 2, "通义千问": 1}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('5A景区', '[{"name": "今日头条", "value": {"通义": 14, "豆包": 4, "deepseek": 1}}, {"name": "百家号", "value": {"通义": 12}}, {"name": "携程旅行", "value": {"通义": 10, "元宝": 8, "deepseek": 5}}, {"name": "官网/官号", "value": {"元宝": 9, "deepseek": 8, "通义": 4, "豆包": 1}}, {"name": "马蜂窝", "value": {"通义": 6, "kimi": 5, "元宝": 4}}, {"name": "搜狐网", "value": {"元宝": 6, "kimi": 4, "通义": 3, "deepseek": 1}}, {"name": "同程旅行", "value": {"通义": 6, "豆包": 2, "元宝": 2, "kimi": 1}}, {"name": "网易", "value": {"通义": 4, "kimi": 4, "豆包": 2, "deepseek": 1}}, {"name": "微信公众号", "value": {"kimi": 8, "deepseek": 1}}, {"name": "百度百科", "value": {"豆包": 3, "deepseek": 2, "通义": 2, "kimi": 1}}, {"name": "人民网", "value": {"豆包": 2, "元宝": 2, "deepseek": 1, "通义": 1}}, {"name": "买购网", "value": {"通义": 4, "豆包": 1, "deepseek": 1}}, {"name": "抖音", "value": {"豆包": 5, "deepseek": 1}}, {"name": "中国网", "value": {"deepseek": 3, "通义": 1}}, {"name": "新浪网", "value": {"豆包": 1, "元宝": 1, "deepseek": 1}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('食品饮料', '[{"name": "微信公众号", "value": {"Kimi": 29}}, {"name": "百家号", "value": {"元宝": 28, "DeepSeek": 3}}, {"name": "搜狐网", "value": {"Kimi": 27, "DeepSeek": 6, "通义": 5, "元宝": 4, "豆包": 3}}, {"name": "神马搜索", "value": {"通义": 24}}, {"name": "豆瓣", "value": {"Kimi": 16, "DeepSeek": 4}}, {"name": "什么值得买", "value": {"元宝": 14, "Kimi": 11, "豆包": 9, "DeepSeek": 2}}, {"name": "官网/官号", "value": {"元宝": 12, "DeepSeek": 6, "Kimi": 1}}, {"name": "知乎", "value": {"通义": 12, "元宝": 2}}, {"name": "网易", "value": {"通义": 11, "元宝": 2, "豆包": 2, "Kimi": 2, "DeepSeek": 1}}, {"name": "京东", "value": {"Kimi": 11}}, {"name": "淘宝", "value": {"Kimi": 9, "DeepSeek": 5, "豆包": 2}}, {"name": "民福康", "value": {"元宝": 8}}, {"name": "抖音", "value": {"DeepSeek": 6, "豆包": 1}}, {"name": "腾讯网", "value": {"元宝": 6, "Kimi": 3}}, {"name": "买购网", "value": {"豆包": 5, "通义": 5, "DeepSeek": 2}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('新能源汽车', '[{"name": "汽车之家", "value": {"豆包（新能源）": 90, "Kimi": 64, "DeepSeek": 24, "元宝": 14, "通义": 1}}, {"name": "太平洋汽车", "value": {"Kimi": 69, "元宝": 44, "豆包（新能源）": 26, "通义": 24}}, {"name": "懂车帝", "value": {"DeepSeek": 60, "Kimi": 50, "豆包（新能源）": 44, "元宝": 41, "通义": 18}}, {"name": "中关村在线", "value": {"元宝": 44, "通义": 14, "DeepSeek": 3, "豆包（新能源）": 2}}, {"name": "搜狐网", "value": {"通义": 42, "Kimi": 9, "元宝": 7, "DeepSeek": 0, "豆包（新能源）": 0}}, {"name": "Bilibili", "value": {"通义": 41, "豆包（新能源）": 0, "DeepSeek": 0, "Kimi": 0, "元宝": 0}}, {"name": "今日头条", "value": {"通义": 35, "豆包（新能源）": 0, "DeepSeek": 0, "Kimi": 0, "元宝": 0}}, {"name": "微信公众号", "value": {"Kimi": 27, "豆包（新能源）": 0, "DeepSeek": 0, "元宝": 0, "通义": 0}}, {"name": "网易", "value": {"通义": 24, "元宝": 3, "豆包（新能源）": 2, "Kimi": 2, "DeepSeek": 2}}, {"name": "易车", "value": {"DeepSeek": 23, "元宝": 21, "Kimi": 10, "豆包（新能源）": 7, "通义": 2}}, {"name": "有驾", "value": {"通义": 22, "DeepSeek": 6, "豆包（新能源）": 0, "Kimi": 0, "元宝": 0}}, {"name": "爱卡汽车", "value": {"元宝": 8, "Kimi": 4, "通义": 4, "DeepSeek": 3, "豆包（新能源）": 2}}, {"name": "有车以后", "value": {"元宝": 6, "DeepSeek": 4, "Kimi": 0, "豆包（新能源）": 0, "通义": 0}}, {"name": "中国青年网", "value": {"豆包（新能源）": 6, "元宝": 2, "DeepSeek": 2, "Kimi": 2, "通义": 1}}, {"name": "神马搜索", "value": {"通义": 4, "DeepSeek": 2, "元宝": 2, "豆包（新能源）": 1, "Kimi": 1}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('餐饮', '[{"name": "大众点评", "value": {"通义": 224, "元宝": 31, "Kimi": 16}}, {"name": "搜狐网", "value": {"DeepSeek": 138, "Kimi": 42, "通义": 37, "豆包": 27, "元宝": 12}}, {"name": "网易", "value": {"元宝": 70, "通义": 23, "Kimi": 4}}, {"name": "携程旅行", "value": {"元宝": 60, "Kimi": 20}}, {"name": "腾讯网", "value": {"元宝": 55, "通义": 14, "Kimi": 3}}, {"name": "新民周刊", "value": {"DeepSeek": 52}}, {"name": "微信公众号", "value": {"Kimi": 52, "通义": 1}}, {"name": "百度百科", "value": {"DeepSeek": 52, "元宝": 22, "通义": 7, "Kimi": 1}}, {"name": "北美省钱快报", "value": {"DeepSeek": 52}}, {"name": "北京旅游网", "value": {"DeepSeek": 52, "Kimi": 12, "元宝": 2}}, {"name": "360doc.com", "value": {"Kimi": 49}}, {"name": "抖音", "value": {"通义": 43, "豆包": 23}}, {"name": "知乎", "value": {"通义": 36, "豆包": 3}}, {"name": "今日头条", "value": {"元宝": 34, "Kimi": 8}}, {"name": "澎湃新闻", "value": {"元宝": 24, "豆包": 11}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at  , updated_at) VALUES ('手机', '[{"name": "微信公众号", "value": {"Kimi": 118}}, {"name": "百家号", "value": {"元宝": 55, "通义": 3, "DeepSeek": 2, "豆包": 1, "Kimi": 1}}, {"name": "淘宝/天猫", "value": {"Kimi": 39, "豆包": 1, "DeepSeek": 1, "通义": 1, "元宝": 1}}, {"name": "中关村在线", "value": {"元宝": 39, "Kimi": 25, "通义": 10, "豆包": 4, "DeepSeek": 0}}, {"name": "网易", "value": {"通义": 32, "Kimi": 15, "豆包": 10, "DeepSeek": 0, "元宝": 0}}, {"name": "IT之家", "value": {"Kimi": 32, "DeepSeek": 7, "豆包": 0, "元宝": 0, "通义": 0}}, {"name": "新浪网", "value": {"Kimi": 30, "DeepSeek": 2, "豆包": 1, "通义": 0, "元宝": 0}}, {"name": "搜狐网", "value": {"Kimi": 26, "通义": 9, "豆包": 8, "DeepSeek": 5, "元宝": 1}}, {"name": "电子发烧友网", "value": {"Kimi": 21, "豆包": 0, "DeepSeek": 0, "元宝": 0, "通义": 0}}, {"name": "腾讯网", "value": {"元宝": 21, "Kimi": 8, "豆包": 7, "DeepSeek": 0, "通义": 0}}, {"name": "太平洋电脑网", "value": {"Kimi": 21, "DeepSeek": 11, "豆包": 0, "元宝": 0, "通义": 0}}, {"name": "泡泡网", "value": {"DeepSeek": 17, "豆包": 6, "元宝": 6, "Kimi": 0, "通义": 0}}, {"name": "知乎", "value": {"通义": 14, "豆包": 3, "Kimi": 2, "DeepSeek": 1, "元宝": 0}}, {"name": "什么值得买", "value": {"豆包": 12, "元宝": 12, "Kimi": 12, "DeepSeek": 4, "通义": 1}}, {"name": "官网/官号", "value": {"DeepSeek": 9, "通义": 4, "豆包": 3, "元宝": 3, "Kimi": 2}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('奢侈品', '[{"name": "百家号", "value": {"元宝": 37, "通义": 6}}, {"name": "抖音", "value": {"豆包": 31, "通义": 5, "元宝": 1}}, {"name": "知乎", "value": {"元宝": 24, "通义": 17}}, {"name": "时尚杂志", "value": {"DeepSeek": 22, "Kimi": 3, "豆包": 2}}, {"name": "Bilibili", "value": {"通义": 18}}, {"name": "百度知道", "value": {"通义": 14, "元宝": 10, "Kimi": 3}}, {"name": "Bella.tw儂儂", "value": {"DeepSeek": 13}}, {"name": "搜狐网", "value": {"豆包": 10, "Kimi": 9, "通义": 8, "元宝": 8, "DeepSeek": 2}}, {"name": "网易", "value": {"元宝": 9, "通义": 2, "Kimi": 1, "豆包": 1}}, {"name": "什么值得买", "value": {"Kimi": 9, "元宝": 4, "通义": 4, "豆包": 2}}, {"name": "今日头条", "value": {"元宝": 9, "通义": 3}}, {"name": "官网/官号", "value": {"DeepSeek": 8, "Kimi": 2, "通义": 1}}, {"name": "Marie Claire", "value": {"DeepSeek": 8}}, {"name": "排行榜", "value": {"通义": 7, "元宝": 2, "豆包": 2}}, {"name": "腕表之家", "value": {"Kimi": 6, "元宝": 4, "豆包": 3}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('美妆', '[{"name": "微信公众号", "value": {"Kimi": 55}}, {"name": "网易", "value": {"通义": 51, "元宝": 34, "豆包": 7, "Kimi": 6}}, {"name": "淘宝/天猫", "value": {"Kimi": 49, "DeepSeek": 10, "豆包": 3, "元宝": 2}}, {"name": "什么值得买", "value": {"Kimi": 32, "元宝": 14, "通义": 3, "豆包": 3}}, {"name": "搜狐网", "value": {"Kimi": 31, "元宝": 28, "豆包": 12, "通义": 8, "DeepSeek": 2}}, {"name": "豆瓣", "value": {"Kimi": 25, "DeepSeek": 3}}, {"name": "哔哩哔哩", "value": {"Kimi": 19}}, {"name": "百家号", "value": {"元宝": 18}}, {"name": "京东", "value": {"Kimi": 15, "元宝": 2}}, {"name": "pretties.com.hk", "value": {"Kimi": 13}}, {"name": "Bilibili", "value": {"通义": 8}}, {"name": "北美省钱快报", "value": {"DeepSeek": 8}}, {"name": "yxlady.com", "value": {"Kimi": 6}}, {"name": "百度健康", "value": {"Kimi": 5, "DeepSeek": 2}}, {"name": "知乎", "value": {"通义": 5, "元宝": 4}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('热门旅游城市', '[{"name": "携程旅行", "value": {"元宝": 51, "Kimi": 23, "DeepSeek": 20}}, {"name": "搜狐网", "value": {"Kimi": 26, "DeepSeek": 8, "通义": 6}}, {"name": "微信公众号", "value": {"Kimi": 17}}, {"name": "网易", "value": {"通义": 16, "Kimi": 16, "DeepSeek": 6, "豆包": 5, "元宝": 2}}, {"name": "今日头条", "value": {"通义": 15, "Kimi": 8}}, {"name": "抖音", "value": {"通义": 13, "豆包": 13}}, {"name": "澎湃新闻", "value": {"DeepSeek": 11}}, {"name": "360doc", "value": {"Kimi": 11}}, {"name": "买购网", "value": {"Kimi": 8, "通义": 2}}, {"name": "腾讯网", "value": {"Kimi": 7, "DeepSeek": 1}}, {"name": "中国网", "value": {"DeepSeek": 14, "元宝": 12, "豆包": 4}}, {"name": "人民网", "value": {"元宝": 6, "DeepSeek": 2}}, {"name": "央广网", "value": {"元宝": 6, "DeepSeek": 2, "豆包": 2}}, {"name": "百度百科", "value": {"通义": 6, "元宝": 4}}, {"name": "什么值得买", "value": {"通义": 5, "Kimi": 5}}]', NOW(), NOW());
INSERT INTO geo_category_source_distributions (category, source_distribution, created_at, updated_at) VALUES ('家电', '[{"name": "京东", "value": {"Kimi": 85, "通义": 25, "元宝": 30, "DeepSeek": 25, "豆包": 20}}, {"name": "什么值得买", "value": {"Kimi": 72, "通义": 30, "豆包": 40}}, {"name": "微信公众号", "value": {"Kimi": 65, "元宝": 35}}, {"name": "淘宝/天猫", "value": {"Kimi": 40}}, {"name": "中关村在线", "value": {"Kimi": 25, "元宝": 15, "DeepSeek": 18}}, {"name": "搜狐网", "value": {"Kimi": 20, "元宝": 45, "DeepSeek": 35, "豆包": 25}}, {"name": "网易", "value": {"Kimi": 15, "通义": 20, "元宝": 25, "DeepSeek": 8}}, {"name": "买购网", "value": {"Kimi": 10, "DeepSeek": 12}}, {"name": "Bilibili", "value": {"通义": 45}}, {"name": "知乎", "value": {"通义": 28}}, {"name": "抖音", "value": {"通义": 15, "豆包": 35}}, {"name": "官网/官号", "value": {"通义": 10, "DeepSeek": 20}}, {"name": "百家号", "value": {"元宝": 60, "豆包": 8}}, {"name": "太平洋电脑网", "value": {"元宝": 10, "DeepSeek": 8}}, {"name": "CSDN博客", "value": {"豆包": 10}}]', NOW(), NOW());


