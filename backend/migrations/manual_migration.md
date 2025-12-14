# 数据库字段升级 - 手动操作指南

## 问题描述

由于GEO-STREAM完整数据包含详细的品牌分析、情感分析和五维评分，导致JSON数据超过了MySQL TEXT字段的64KB限制。

错误信息：
```
Data too long for column 'visualization_data' at row 1
```

## 解决方案

将以下字段从 `TEXT` (最大64KB) 升级为 `LONGTEXT` (最大4GB)：
- `report_content`
- `visualization_data`
- `brand_analysis_results`

## 方法一：使用迁移脚本（推荐）

```bash
cd backend
./migrations/run_migration.sh
```

脚本会自动：
1. 读取 .env 配置
2. 连接数据库
3. 执行字段升级
4. 验证结果

## 方法二：手动执行SQL

### 1. 连接到MySQL
```bash
mysql -h localhost -u root -p geo_studio
```

### 2. 执行升级SQL
```sql
ALTER TABLE geo_reports 
    MODIFY COLUMN report_content LONGTEXT COMMENT 'Markdown格式的报告内容',
    MODIFY COLUMN visualization_data LONGTEXT COMMENT 'JSON格式的可视化数据',
    MODIFY COLUMN brand_analysis_results LONGTEXT COMMENT 'JSON格式的品牌分析结果';
```

### 3. 验证修改
```sql
DESCRIBE geo_reports;
```

应该看到：
```
+---------------------------+--------------+------+-----+---------+----------------+
| Field                     | Type         | Null | Key | Default | Extra          |
+---------------------------+--------------+------+-----+---------+----------------+
| report_content            | longtext     | YES  |     | NULL    |                |
| visualization_data        | longtext     | YES  |     | NULL    |                |
| brand_analysis_results    | longtext     | YES  |     | NULL    |                |
+---------------------------+--------------+------+-----+---------+----------------+
```

## 方法三：使用Python脚本

```bash
cd backend
source venv/bin/activate
python -c "
from app import create_app, db
from models import Report
app = create_app()
with app.app_context():
    # SQLAlchemy会根据模型定义自动更新
    db.create_all()
    print('✅ 数据库更新完成')
"
```

## 数据大小对比

### TEXT vs LONGTEXT

| 类型       | 最大长度      | 存储需求        | 适用场景      |
|-----------|--------------|----------------|--------------|
| TEXT      | 64 KB        | 2字节 + 数据    | 简单报告      |
| MEDIUMTEXT| 16 MB        | 3字节 + 数据    | 中等报告      |
| LONGTEXT  | 4 GB         | 4字节 + 数据    | 完整GEO数据   |

### 实际数据大小示例

当前测试任务（5问题 × 5模型）的数据大小：
- `visualization_data`: ~100KB
- `brand_analysis_results`: ~85KB
- `report_content`: ~3KB

总计约 **188KB**，已超过TEXT的64KB限制。

如果后续增加到 10问题 × 5模型，数据量可能达到 **400KB+**。

## 注意事项

1. **备份数据**：虽然ALTER操作不会丢失数据，但建议先备份
   ```bash
   mysqldump -u root -p geo_studio geo_reports > backup_reports.sql
   ```

2. **锁表时间**：ALTER TABLE会锁表，但LONGTEXT转换通常很快（秒级）

3. **存储空间**：LONGTEXT不会预分配空间，只占用实际数据大小

4. **索引限制**：LONGTEXT字段不能直接建索引（我们已经在task_id上有索引）

5. **性能影响**：LONGTEXT字段的读取性能与TEXT相同，不会影响查询速度

## 重启服务

修改完成后，重启后端服务：

```bash
cd backend
pkill -9 -f "python.*app.py"
./start.sh
```

## 验证修复

1. 创建新任务（5问题 × 2模型）
2. 等待任务完成
3. 检查日志，不应再出现 "Data too long" 错误
4. 查看报告页面，数据应该完整显示

## 常见问题

### Q: 会丢失现有数据吗？
A: 不会。ALTER MODIFY操作会保留所有现有数据。

### Q: 需要多长时间？
A: 通常几秒钟。具体取决于表中已有的数据量。

### Q: 可以回滚吗？
A: 可以，但如果已经存储了超过64KB的数据，回滚后那些数据会被截断。

### Q: 为什么不用MEDIUMTEXT？
A: LONGTEXT和MEDIUMTEXT的性能差异可以忽略，直接用LONGTEXT为未来扩展留足空间。

## 相关文件

- `models.py`: SQLAlchemy模型定义（已更新）
- `migrations/update_text_fields_to_longtext.sql`: SQL迁移脚本
- `migrations/run_migration.sh`: 自动迁移脚本

