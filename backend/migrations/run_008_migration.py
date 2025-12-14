#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
执行 008_add_email_and_required_fields 迁移
添加邮箱字段（可选），并将微信号和公司名称改为必填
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
print("执行数据库迁移: 008_add_email_and_required_fields")
print("=" * 50)
print(f"数据库: {db_config['host']}:{db_config['port']}/{db_config['database']}")
print()

try:
    # 连接数据库
    connection = pymysql.connect(**db_config)
    cursor = connection.cursor()
    
    # 检查字段状态
    cursor.execute("DESCRIBE geo_users")
    columns = {col[0]: col for col in cursor.fetchall()}
    
    has_email = 'email' in columns
    wechat_id_nullable = columns.get('wechat_id', [None, None, 'YES'])[2] == 'YES'
    company_name_nullable = columns.get('company_name', [None, None, 'YES'])[2] == 'YES'
    
    # 1. 为现有用户设置默认微信号（如果微信号为空）
    print("步骤1: 为现有用户设置默认微信号...")
    try:
        cursor.execute("""
            UPDATE geo_users
            SET wechat_id = CONCAT('wechat_', id)
            WHERE wechat_id IS NULL OR wechat_id = ''
        """)
        affected = cursor.rowcount
        print(f"[OK] 已更新 {affected} 条记录的微信号")
    except Exception as e:
        print(f"[WARN] 更新微信号失败: {e}")
    
    # 2. 为现有用户设置默认公司名称（如果公司名称为空）
    print("步骤2: 为现有用户设置默认公司名称...")
    try:
        cursor.execute("""
            UPDATE geo_users
            SET company_name = CONCAT('公司_', id)
            WHERE company_name IS NULL OR company_name = ''
        """)
        affected = cursor.rowcount
        print(f"[OK] 已更新 {affected} 条记录的公司名称")
    except Exception as e:
        print(f"[WARN] 更新公司名称失败: {e}")
    
    # 3. 添加邮箱字段（如果不存在）
    if not has_email:
        print("步骤3: 添加邮箱字段...")
        try:
            cursor.execute("""
                ALTER TABLE geo_users
                ADD COLUMN email VARCHAR(128) NULL COMMENT '用户邮箱' AFTER company_name
            """)
            print("[OK] email 字段添加成功")
        except pymysql.err.OperationalError as e:
            error_msg = str(e)
            if 'Duplicate column name' in error_msg:
                print(f"[WARN] email 字段已存在，跳过")
            else:
                print(f"[ERROR] 添加 email 字段失败: {error_msg}")
                raise
    else:
        print("[OK] email 字段已存在，跳过")
    
    # 4. 修改微信号字段为必填
    if wechat_id_nullable:
        print("步骤4: 修改微信号字段为必填...")
        try:
            # 再次确保所有记录都有微信号
            cursor.execute("""
                UPDATE geo_users
                SET wechat_id = CONCAT('wechat_', id)
                WHERE wechat_id IS NULL OR wechat_id = ''
            """)
            cursor.execute("""
                ALTER TABLE geo_users
                MODIFY COLUMN wechat_id VARCHAR(64) NOT NULL COMMENT '微信号'
            """)
            print("[OK] wechat_id 字段已设置为必填")
        except Exception as e:
            print(f"[ERROR] 修改 wechat_id 字段失败: {e}")
            raise
    else:
        print("[OK] wechat_id 字段已为必填，跳过")
    
    # 5. 修改公司名称字段为必填
    if company_name_nullable:
        print("步骤5: 修改公司名称字段为必填...")
        try:
            # 再次确保所有记录都有公司名称
            cursor.execute("""
                UPDATE geo_users
                SET company_name = CONCAT('公司_', id)
                WHERE company_name IS NULL OR company_name = ''
            """)
            cursor.execute("""
                ALTER TABLE geo_users
                MODIFY COLUMN company_name VARCHAR(128) NOT NULL COMMENT '公司名称'
            """)
            print("[OK] company_name 字段已设置为必填")
        except Exception as e:
            print(f"[ERROR] 修改 company_name 字段失败: {e}")
            raise
    else:
        print("[OK] company_name 字段已为必填，跳过")
    
    # 6. 为邮箱字段添加索引（如果不存在）
    print("步骤6: 为邮箱字段添加索引...")
    try:
        cursor.execute("SHOW INDEX FROM geo_users WHERE Key_name = 'idx_email'")
        if cursor.fetchone():
            print("[WARN] idx_email 索引已存在，跳过")
        else:
            cursor.execute("ALTER TABLE geo_users ADD INDEX idx_email (email)")
            print("[OK] idx_email 索引添加成功")
    except pymysql.err.OperationalError as e:
        error_msg = str(e)
        if 'Duplicate key name' in error_msg:
            print(f"[WARN] idx_email 索引已存在，跳过")
        else:
            print(f"[WARN] 添加索引失败: {error_msg}")
    except Exception as e:
        print(f"[WARN] 添加索引失败: {e}")
    
    connection.commit()
    print()
    print("[OK] 迁移执行完成！")
    
    # 验证字段状态
    cursor.execute("DESCRIBE geo_users")
    columns = cursor.fetchall()
    
    print("\n当前 geo_users 表的字段列表:")
    for col in columns:
        nullable = "NULL" if col[2] == 'YES' else "NOT NULL"
        print(f"  - {col[0]} ({col[1]}) {nullable}")
    
    column_dict = {col[0]: col for col in columns}
    has_email = 'email' in column_dict
    wechat_id_nullable = column_dict.get('wechat_id', [None, None, 'YES'])[2] == 'YES'
    company_name_nullable = column_dict.get('company_name', [None, None, 'YES'])[2] == 'YES'
    
    if has_email:
        print("\n[OK] email 字段已成功添加到 geo_users 表")
    else:
        print("\n[ERROR] email 字段添加失败")
    
    if not wechat_id_nullable:
        print("[OK] wechat_id 字段已设置为必填")
    else:
        print("[ERROR] wechat_id 字段仍为可选")
    
    if not company_name_nullable:
        print("[OK] company_name 字段已设置为必填")
    else:
        print("[ERROR] company_name 字段仍为可选")
    
    cursor.close()
    connection.close()
    
except Exception as e:
    print(f"[ERROR] 迁移失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

