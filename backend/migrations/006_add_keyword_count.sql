-- 迁移脚本：为 geo_articles 表添加 keyword_count 字段
-- 执行时间：2025-11-28
-- 说明：添加关键词出现次数字段，用于存储关键词在文章中的总出现次数

ALTER TABLE `geo_articles` 
ADD COLUMN `keyword_count` INT(11) DEFAULT 0 COMMENT '关键词在文章中出现的总次数' AFTER `article_length`;

-- 为现有数据计算并更新 keyword_count
-- 注意：这个更新可能需要一些时间，取决于文章数量
UPDATE `geo_articles` 
SET `keyword_count` = (
    SELECT COUNT(*) 
    FROM (
        SELECT 
            CASE 
                WHEN `keywords` IS NULL OR `keywords` = '' THEN 0
                ELSE (
                    SELECT SUM(
                        LENGTH(`final_article`) - LENGTH(REPLACE(LOWER(`final_article`), LOWER(TRIM(SUBSTRING_INDEX(SUBSTRING_INDEX(`keywords`, ',', numbers.n), ',', -1))), ''))
                    ) / GREATEST(LENGTH(TRIM(SUBSTRING_INDEX(SUBSTRING_INDEX(`keywords`, ',', numbers.n), ',', -1))), 1)
                    FROM (
                        SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 
                        UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
                    ) numbers
                    WHERE CHAR_LENGTH(`keywords`) - CHAR_LENGTH(REPLACE(`keywords`, ',', '')) >= numbers.n - 1
                )
            END
        FROM `geo_articles` a2
        WHERE a2.id = `geo_articles`.id
    ) AS temp
)
WHERE `final_article` IS NOT NULL AND `final_article` != '';

-- 简化版本：使用 Python 脚本更新（推荐）
-- 如果上面的 SQL 更新太复杂，可以在 Python 中执行以下逻辑：
-- 1. 查询所有文章
-- 2. 对每篇文章调用 article.update_keyword_count()
-- 3. 提交更改

