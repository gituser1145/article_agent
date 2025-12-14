-- =====================================================
-- 新架构数据库迁移脚本
-- 创建日期: 2025-11-16
-- 说明: 重构任务系统为主任务+子任务架构
-- =====================================================

-- 0. 禁用外键检查（允许删除有外键约束的表）
-- =====================================================
SET FOREIGN_KEY_CHECKS = 0;

-- 1. 删除旧表（保留用户表）
-- =====================================================
-- 删除可能存在的旧表和关联表
DROP TABLE IF EXISTS geo_task_logs;
DROP TABLE IF EXISTS geo_reports;
DROP TABLE IF EXISTS geo_tasks;

-- 重新启用外键检查
SET FOREIGN_KEY_CHECKS = 1;

-- 2. 创建主任务表
-- =====================================================
CREATE TABLE geo_main_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id VARCHAR(64) UNIQUE NOT NULL COMMENT '任务ID (UUID)',
    user_id INT NOT NULL COMMENT '用户ID',
    
    -- 任务基本信息
    task_type VARCHAR(32) DEFAULT 'brand_analysis' COMMENT '任务类型',
    keyword VARCHAR(256) NOT NULL COMMENT '关键词',
    my_brand VARCHAR(128) COMMENT '我的品牌',
    competitor_brands TEXT COMMENT '竞品品牌 (JSON数组)',
    
    -- 任务配置
    questions TEXT NOT NULL COMMENT '问题列表 (JSON数组)',
    selected_models TEXT NOT NULL COMMENT '选择的模型 (JSON数组)',
    
    -- 任务统计
    total_subtasks INT DEFAULT 0 COMMENT '总子任务数 (N问题 × M模型 + 1聚合)',
    completed_subtasks INT DEFAULT 0 COMMENT '已完成子任务数',
    failed_subtasks INT DEFAULT 0 COMMENT '失败子任务数',
    
    -- 任务状态
    status VARCHAR(32) DEFAULT 'pending' COMMENT '任务状态: pending, processing, completed, failed, cancelled',
    progress INT DEFAULT 0 COMMENT '进度 (0-100)',
    error_message TEXT COMMENT '错误信息',
    
    -- 时间记录
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    started_at TIMESTAMP NULL COMMENT '开始时间',
    completed_at TIMESTAMP NULL COMMENT '完成时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    FOREIGN KEY (user_id) REFERENCES geo_users(id) ON DELETE CASCADE,
    INDEX idx_task_id (task_id),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='主任务表';

-- 3. 创建子任务表
-- =====================================================
CREATE TABLE geo_sub_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subtask_id VARCHAR(64) UNIQUE NOT NULL COMMENT '子任务ID (UUID)',
    main_task_id VARCHAR(64) NOT NULL COMMENT '主任务ID',
    
    -- 子任务类型
    task_type VARCHAR(32) NOT NULL COMMENT '子任务类型: analysis(分析), aggregation(聚合)',
    
    -- 分析子任务字段 (task_type = analysis 时使用)
    question TEXT COMMENT '问题内容',
    question_index INT COMMENT '问题索引 (0-based)',
    model_name VARCHAR(32) COMMENT '模型名称: DeepSeek, Kimi, DouBao, Qwen, 元宝',
    
    -- 执行结果
    result LONGTEXT COMMENT '执行结果 (JSON格式)',
    
    -- 任务状态
    status VARCHAR(32) DEFAULT 'pending' COMMENT '状态: pending, processing, completed, failed',
    retry_count INT DEFAULT 0 COMMENT '重试次数',
    error_message TEXT COMMENT '错误信息',
    
    -- 时间记录
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    started_at TIMESTAMP NULL COMMENT '开始时间',
    completed_at TIMESTAMP NULL COMMENT '完成时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    FOREIGN KEY (main_task_id) REFERENCES geo_main_tasks(task_id) ON DELETE CASCADE,
    INDEX idx_subtask_id (subtask_id),
    INDEX idx_main_task_id (main_task_id),
    INDEX idx_status (status),
    INDEX idx_type_status (task_type, status),
    INDEX idx_main_question (main_task_id, question_index),
    INDEX idx_pending_analysis (status, task_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='子任务表 - 存储分析和聚合子任务';

-- 4. 创建报告表
-- =====================================================
CREATE TABLE geo_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id VARCHAR(64) UNIQUE NOT NULL COMMENT '关联主任务ID',
    user_id INT NOT NULL COMMENT '用户ID',
    
    -- 报告内容
    report_content LONGTEXT COMMENT 'Markdown格式的报告',
    visualization_data LONGTEXT COMMENT '可视化数据 (JSON)',
    
    -- 报告元信息
    report_title VARCHAR(256) COMMENT '报告标题',
    report_type VARCHAR(32) DEFAULT 'geo_stream' COMMENT '报告类型',
    
    -- 统计信息
    view_count INT DEFAULT 0 COMMENT '查看次数',
    download_count INT DEFAULT 0 COMMENT '下载次数',
    
    -- 时间记录
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (task_id) REFERENCES geo_main_tasks(task_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES geo_users(id) ON DELETE CASCADE,
    INDEX idx_task_id (task_id),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='报告表 - 存储最终生成的报告';

-- 5. 插入测试数据（可选）
-- =====================================================
-- INSERT INTO geo_main_tasks (task_id, user_id, keyword, my_brand, competitor_brands, questions, selected_models, status, total_subtasks)
-- VALUES 
-- ('test-task-001', 1, '自行车', '捷安特', '["美利达", "喜德盛"]', 
--  '["通勤用自行车推荐哪款？", "3000元以内山地车推荐"]', 
--  '["DeepSeek", "Kimi", "DouBao"]', 
--  'pending', 7);

-- =====================================================
-- 迁移完成
-- =====================================================
-- 确保外键检查已启用
SET FOREIGN_KEY_CHECKS = 1;

-- 执行后请验证:
-- 1. SELECT COUNT(*) FROM geo_main_tasks;
-- 2. SELECT COUNT(*) FROM geo_sub_tasks;
-- 3. SELECT COUNT(*) FROM geo_reports;
-- 4. SHOW CREATE TABLE geo_main_tasks;
-- 5. SHOW CREATE TABLE geo_sub_tasks;

