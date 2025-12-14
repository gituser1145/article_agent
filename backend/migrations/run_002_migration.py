#!/usr/bin/env python3
"""
执行 002_add_user_is_active 迁移
"""
import os
import sys
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
import pymysql

# 加载环境变量
env_file = Path(__file__).parent.parent / 'static' / 'config.env'
load_dotenv(env_file)

# 数据库配置
db_config = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'geo_studio'),
    'charset': 'utf8mb4'
}

print("=" * 50)
print("执行数据库迁移: 002_add_user_is_active")
print("=" * 50)
print(f"数据库: {db_config['host']}:{db_config['port']}/{db_config['database']}")
print()

try:
    # 连接数据库
    connection = pymysql.connect(**db_config)
    cursor = connection.cursor()
    
    # 读取 SQL 文件
    sql_file = Path(__file__).parent / '002_add_user_is_active.sql'
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # 执行 SQL 语句
    for statement in sql_content.split(';'):
        statement = statement.strip()
        if statement and not statement.startswith('--'):
            print(f"执行: {statement[:80]}...")
            cursor.execute(statement)
    
    connection.commit()
    print()
    print("✅ 迁移执行成功！")
    print()
    
    # 验证字段是否添加成功
    cursor.execute("DESCRIBE geo_users")
    columns = cursor.fetchall()
    
    has_is_active = any(col[0] == 'is_active' for col in columns)
    if has_is_active:
        print("✅ is_active 字段已成功添加到 geo_users 表")
    else:
        print("❌ is_active 字段添加失败")
    
    cursor.close()
    connection.close()
    
except Exception as e:
    print(f"❌ 迁移失败: {e}")
    sys.exit(1)

