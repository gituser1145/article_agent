#!/bin/bash

# =====================================================
# 数据库迁移执行脚本
# =====================================================

echo "========================================"
echo "🚀 开始数据库迁移到新架构"
echo "========================================"
echo ""

# 获取脚本所在目录
SCRIPT_DIR=$(dirname "$0")
cd "$SCRIPT_DIR/.."

# 加载环境变量（忽略注释行）
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | grep -v '^$' | xargs)
    echo "✓ 从 .env 加载配置"
elif [ -f "env.example" ]; then
    export $(grep -v '^#' env.example | grep -v '^$' | xargs)
    echo "✓ 从 env.example 加载配置"
else
    echo "❌ 错误: 找不到 .env 或 env.example 文件"
    exit 1
fi

# 检查必要的环境变量
if [ -z "$DB_HOST" ] || [ -z "$DB_USER" ] || [ -z "$DB_NAME" ]; then
    echo "❌ 错误: 缺少必要的数据库配置"
    echo "请检查 env.example 文件中的以下配置:"
    echo "  - DB_HOST"
    echo "  - DB_USER"
    echo "  - DB_PASSWORD"
    echo "  - DB_NAME"
    exit 1
fi

echo "数据库配置:"
echo "  Host: $DB_HOST"
echo "  User: $DB_USER"
echo "  Database: $DB_NAME"
echo ""

# 确认操作
read -p "⚠️  警告: 此操作将删除 geo_tasks 和 geo_reports 表的所有数据！是否继续？(yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "❌ 操作已取消"
    exit 0
fi

echo ""
echo "========================================"
echo "📦 执行迁移脚本..."
echo "========================================"

# 执行迁移
mysql -h"$DB_HOST" -u"$DB_USER" -p"$DB_PASSWORD" "$DB_NAME" < migrations/001_new_architecture.sql

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "✅ 迁移成功完成！"
    echo "========================================"
    echo ""
    echo "新表结构:"
    echo "  - geo_main_tasks   (主任务表)"
    echo "  - geo_sub_tasks    (子任务表)"
    echo "  - geo_reports      (报告表)"
    echo ""
    echo "验证表创建:"
    mysql -h"$DB_HOST" -u"$DB_USER" -p"$DB_PASSWORD" "$DB_NAME" -e "SHOW TABLES LIKE 'geo_%';"
    echo ""
    echo "========================================"
    echo "🎉 可以开始使用新架构了！"
    echo "========================================"
else
    echo ""
    echo "========================================"
    echo "❌ 迁移失败！"
    echo "========================================"
    echo "请检查错误信息并重试"
    exit 1
fi
