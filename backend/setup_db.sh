#!/bin/bash
# 数据库初始化脚本

# 检查是否配置了 .env
if [ ! -f .env ]; then
    echo "错误: 未找到 .env 文件。请先复制 env.example 为 .env 并配置数据库信息。"
    exit 1
fi

# 从 .env 读取数据库配置 (简单的 grep 提取)
DB_HOST=$(grep DB_HOST .env | cut -d '=' -f2)
DB_PORT=$(grep DB_PORT .env | cut -d '=' -f2)
DB_USER=$(grep DB_USER .env | cut -d '=' -f2)
DB_PASSWORD=$(grep DB_PASSWORD .env | cut -d '=' -f2)
DB_NAME=$(grep DB_NAME .env | cut -d '=' -f2)

# 如果提取为空，尝试默认值
DB_HOST=${DB_HOST:-localhost}
DB_PORT=${DB_PORT:-3306}
DB_USER=${DB_USER:-root}
DB_NAME=${DB_NAME:-geo_studio}

echo "========================================"
echo "准备初始化数据库: $DB_NAME"
echo "主机: $DB_HOST:$DB_PORT"
echo "用户: $DB_USER"
echo "========================================"
echo "⚠️  警告: 这将重建所有表结构，现有数据可能会丢失！"
read -p "是否继续? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "已取消"
    exit 1
fi

# 检查 mysql 命令是否存在
if ! command -v mysql &> /dev/null; then
    echo "错误: 未找到 mysql 命令行工具。请安装 MySQL 客户端或手动运行 init_db.sql"
    echo "手动命令: mysql -h $DB_HOST -P $DB_PORT -u $DB_USER -p $DB_NAME < init_db.sql"
    exit 1
fi

# 执行 SQL
echo "正在导入 init_db.sql ..."
mysql -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER" -p"$DB_PASSWORD" "$DB_NAME" < init_db.sql

if [ $? -eq 0 ]; then
    echo "✅ 数据库初始化成功！"
else
    echo "❌ 数据库初始化失败，请检查配置或错误信息。"
    exit 1
fi

