#!/usr/bin/env python3
"""
数据库字段升级脚本
将TEXT字段升级为LONGTEXT以支持大数据量
"""
import pymysql
from config import Config
from logger import logger

def migrate_database():
    """执行数据库迁移"""
    try:
        # 连接数据库
        connection = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        logger.info("=" * 50)
        logger.info("开始数据库字段升级...")
        logger.info("=" * 50)
        
        # 执行字段升级
        sql = """
        ALTER TABLE geo_reports 
            MODIFY COLUMN report_content LONGTEXT COMMENT 'Markdown格式的报告内容',
            MODIFY COLUMN visualization_data LONGTEXT COMMENT 'JSON格式的可视化数据',
            MODIFY COLUMN brand_analysis_results LONGTEXT COMMENT 'JSON格式的品牌分析结果'
        """
        
        cursor.execute(sql)
        connection.commit()
        
        logger.info("✅ 字段升级成功！")
        logger.info("")
        logger.info("已将以下字段从 TEXT 升级为 LONGTEXT:")
        logger.info("  - report_content")
        logger.info("  - visualization_data")
        logger.info("  - brand_analysis_results")
        logger.info("")
        logger.info("现在可以存储更大的数据（最大4GB）")
        logger.info("")
        
        # 验证修改
        cursor.execute("""
            SELECT 
                COLUMN_NAME, 
                DATA_TYPE, 
                CHARACTER_MAXIMUM_LENGTH
            FROM 
                INFORMATION_SCHEMA.COLUMNS
            WHERE 
                TABLE_SCHEMA = %s 
                AND TABLE_NAME = 'geo_reports'
                AND COLUMN_NAME IN ('report_content', 'visualization_data', 'brand_analysis_results')
        """, (Config.DB_NAME,))
        
        results = cursor.fetchall()
        logger.info("字段信息验证:")
        for row in results:
            logger.info(f"  {row[0]}: {row[1]} (max_length: {row[2] if row[2] else 'unlimited'})")
        
        logger.info("")
        logger.info("=" * 50)
        logger.info("迁移完成！")
        logger.info("=" * 50)
        
        cursor.close()
        connection.close()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 迁移失败: {str(e)}")
        return False

if __name__ == "__main__":
    success = migrate_database()
    exit(0 if success else 1)

