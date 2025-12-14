#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
执行 005_add_user_wechat_company 迁移
为 geo_users 表添加 wechat_id 和 company_name 字段
"""
import os
import sys
from pathlib import Path

# 设置控制台编码为 UTF-8（Windows）
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
import pymysql

# 加载环境变量
env_file = Path(__file__).parent.parent / '.env'
if env_file.exists():
    load_dotenv(env_file)

# 数据库配置
db_config = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'geo_studio'),
    'charset': 'utf8mb4'
}

# 如果环境变量未设置，尝试从 config.py 读取
if not os.getenv('DB_HOST'):
    try:
        from config import Config
        db_config = {
            'host': Config.DB_HOST,
            'port': Config.DB_PORT,
            'user': Config.DB_USER,
            'password': Config.DB_PASSWORD,
            'database': Config.DB_NAME,
            'charset': 'utf8mb4'
        }
    except:
        pass

print("=" * 50)
print("执行数据库迁移: 005_add_user_wechat_company")
print("=" * 50)
print(f"数据库: {db_config['host']}:{db_config['port']}/{db_config['database']}")
print()

try:
    # 连接数据库
    connection = pymysql.connect(**db_config)
    cursor = connection.cursor()
    
    # 检查字段是否已存在
    cursor.execute("DESCRIBE geo_users")
    columns = [col[0] for col in cursor.fetchall()]
    
    has_wechat_id = 'wechat_id' in columns
    has_company_name = 'company_name' in columns
    
    if has_wechat_id and has_company_name:
        print("[OK] wechat_id 和 company_name 字段已存在，无需迁移")
        cursor.close()
        connection.close()
        sys.exit(0)
    
    # 读取 SQL 文件
    sql_file = Path(__file__).parent / '005_add_user_wechat_company.sql'
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # 移除注释并执行 SQL 语句
    # 将整个 SQL 内容作为一个语句执行（因为 ALTER TABLE 可能包含多个 ADD COLUMN）
    lines = sql_content.split('\n')
    sql_lines = []
    for line in lines:
        line = line.strip()
        if line and not line.startswith('--'):
            sql_lines.append(line)
    
    sql_statement = ' '.join(sql_lines)
    print(f"执行 SQL: {sql_statement[:150]}...")
    
    try:
        cursor.execute(sql_statement)
        print(f"[OK] SQL 执行成功")
    except pymysql.err.OperationalError as e:
        error_msg = str(e)
        if 'Duplicate column name' in error_msg:
            print(f"[WARN] 字段已存在，跳过: {error_msg}")
        else:
            print(f"[ERROR] SQL 执行失败: {error_msg}")
            raise
    except Exception as e:
        print(f"[ERROR] 执行出错: {e}")
        raise
    
    connection.commit()
    print()
    print("[OK] 迁移执行成功！")
    print()
    
    # 验证字段是否添加成功
    cursor.execute("DESCRIBE geo_users")
    columns = cursor.fetchall()
    
    print("\n当前 geo_users 表的字段列表:")
    for col in columns:
        print(f"  - {col[0]} ({col[1]})")
    
    column_names = [col[0] for col in columns]
    has_wechat_id = 'wechat_id' in column_names
    has_company_name = 'company_name' in column_names
    
    if has_wechat_id:
        print("\n[OK] wechat_id 字段已成功添加到 geo_users 表")
    else:
        print("\n[ERROR] wechat_id 字段添加失败")
    
    if has_company_name:
        print("[OK] company_name 字段已成功添加到 geo_users 表")
    else:
        print("[ERROR] company_name 字段添加失败")
    
    cursor.close()
    connection.close()
    
except Exception as e:
    print(f"[ERROR] 迁移失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

