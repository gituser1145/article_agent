# GEO Studio 后端

基于Flask的品牌分析系统后端，使用MySQL+任务表实现异步任务调度。

## 功能特性

- ✅ 基于MySQL的任务队列系统（替代Redis+RQ）
- ✅ 多模型LLM支持（DeepSeek、Kimi、豆包、通义千问、腾讯混元）
- ✅ GEO-STREAM五维分析框架
- ✅ 用户认证和JWT Token
- ✅ 任务历史查看和继续创作
- ✅ 完善的日志系统
- ✅ RESTful API设计

## 技术栈

- **框架**: Flask 3.0
- **数据库**: MySQL (通过SQLAlchemy)
- **LLM**: LangChain + 多模型
- **认证**: JWT
- **日志**: Loguru
- **任务调度**: 自研基于MySQL的任务管理器

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境

source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `env.example` 为 `.env` 并配置：

```bash
cp env.example .env
# 编辑.env文件，配置数据库和API密钥
```

**注意**: 由于.gitignore限制，环境变量模板文件名为 `env.example`（没有点号前缀）

### 3. 初始化数据库

**方式1：使用初始化脚本（推荐）**

对于新环境部署，建议使用 `init_db.sql` 脚本来创建数据库表，确保所有字段类型（如LONGTEXT）正确设置。

```bash
mysql -u root -p your_database_name < init_db.sql
```

**方式2：自动创建**

```bash
# 应用启动时会尝试自动创建表（注意：可能默认创建为TEXT而非LONGTEXT）
python app.py
```

### 4. 启动服务

**方式1：使用启动脚本（推荐）**

```bash
./start.sh
```

**方式2：直接运行**

```bash
python app.py
```

服务将在 `http://0.0.0.0:5001` 启动

## API文档

### 认证接口

#### 注册
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "用户名",
  "phone": "手机号",
  "password": "密码",
  "email": "邮箱（可选）"
}
```

#### 登录
```http
POST /api/auth/login
Content-Type: application/json

{
  "phone": "手机号",
  "password": "密码"
}
```

返回：
```json
{
  "message": "登录成功",
  "token": "JWT_TOKEN",
  "user": {...}
}
```

### 问题生成接口

#### 生成问题
```http
POST /api/questions/generate
Authorization: Bearer {token}
Content-Type: application/json

{
  "keyword": "关键词",
  "myBrand": "我的品牌",
  "competitorBrands": ["竞品1", "竞品2"]
}
```

### 任务接口

#### 创建任务
```http
POST /api/tasks/create
Authorization: Bearer {token}
Content-Type: application/json

{
  "keyword": "关键词",
  "myBrand": "我的品牌",
  "competitorBrands": ["竞品1", "竞品2"],
  "questions": ["问题1", "问题2", ...],
  "models": ["DeepSeek", "Kimi"]
}
```

#### 查询任务状态
```http
GET /api/tasks/{task_id}/status
Authorization: Bearer {token}
```

#### 获取任务列表
```http
GET /api/tasks/list?page=1&page_size=20&status=completed
Authorization: Bearer {token}
```

#### 取消任务
```http
POST /api/tasks/{task_id}/cancel
Authorization: Bearer {token}
```

#### 继续创作（基于已有任务）
```http
POST /api/tasks/{task_id}/retry
Authorization: Bearer {token}
```

### 报告接口

#### 获取报告
```http
GET /api/reports/{task_id}
Authorization: Bearer {token}
```

#### 报告列表
```http
GET /api/reports/list?page=1&page_size=20
Authorization: Bearer {token}
```

## 项目结构

```
backend/
├── api/                    # API蓝图
│   ├── auth.py            # 认证API
│   ├── questions.py       # 问题生成API
│   ├── tasks.py           # 任务管理API
│   └── reports.py         # 报告API
├── logs/                   # 日志目录
├── static/                 # 静态文件
│   ├── temp/              # 临时文件
│   └── uploads/           # 上传文件
├── app.py                  # Flask应用入口
├── config.py               # 配置管理
├── models.py               # 数据库模型
├── logger.py               # 日志配置
├── llm_service.py          # LLM服务
├── task_manager.py         # 任务管理器
├── task_processor.py       # 任务处理器
├── requirements.txt        # Python依赖
├── start.sh               # 启动脚本
└── README.md              # 本文件
```

## 核心设计

### 任务调度系统

使用MySQL任务表替代Redis+RQ，实现：

1. **任务创建**: 用户提交任务后立即返回task_id
2. **Worker线程**: 后台运行3个Worker线程轮询待处理任务
3. **状态更新**: 实时更新任务状态和进度
4. **日志记录**: 详细记录任务执行过程
5. **重试机制**: 失败任务自动重试（最多3次）

### 数据库表设计

- **geo_users**: 用户表
- **geo_main_tasks**: 主任务表（核心，存储任务配置和整体进度）
- **geo_sub_tasks**: 子任务表（存储具体的分析和聚合任务）
- **geo_reports**: 报告表（存储最终生成的Markdown报告和JSON数据）
- **geo_task_logs**: 任务日志表（已废弃，日志直接写入文件）

### Worker线程

- 启动时自动创建3个Worker线程
- 每个Worker独立轮询任务队列
- 使用锁机制避免任务重复处理
- 支持优雅关闭

## 配置说明

### 数据库配置

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=geo_studio
```

### LLM API配置

```env
DEEPSEEK_API_KEY=your-key
BAILIAN_API_KEY=your-key
HUOSHANFANGZHOU_API_KEY=your-key
TENCENT_API_KEY=your-key
```

### 任务配置

```python
TASK_MAX_RETRIES = 3          # 最大重试次数
TASK_TIMEOUT = 1800           # 任务超时时间（秒）
TASK_CLEANUP_DAYS = 30        # 任务保留天数
MAX_CONCURRENT_TASKS = 5      # 最大并发任务数
TASK_CHECK_INTERVAL = 5       # 任务检查间隔（秒）
```

## 日志

日志文件位于 `logs/` 目录：

- `app.log`: 应用日志
- `error.log`: 错误日志

## 开发说明

### 添加新的LLM模型

在 `llm_service.py` 的 `_init_models` 方法中添加：

```python
models["ModelName"] = ChatOpenAI(
    model="model-id",
    temperature=0,
    api_key=Config.MODEL_API_KEY,
    base_url="https://api.example.com"
)
```

### 添加新的API端点

1. 在 `api/` 目录创建新的蓝图文件
2. 在 `app.py` 中注册蓝图
3. 使用 `@token_required` 装饰器保护需要认证的端点

## 部署

### 生产环境建议

1. 使用 Gunicorn 作为 WSGI 服务器
2. 使用 Nginx 作为反向代理
3. Worker进程独立部署
4. 配置环境变量为生产模式

```bash
export FLASK_ENV=production
gunicorn -w 4 -b 0.0.0.0:5001 app:app
```

## 性能优化

- 数据库连接池（默认10个连接）
- Worker线程异步处理
- 任务状态缓存
- 日志异步写入

## 故障排除

### 数据库连接失败

检查：
1. MySQL服务是否运行
2. 数据库配置是否正确
3. 网络连接是否正常

### Worker不工作

检查：
1. 查看日志文件
2. 确认任务状态是否为pending
3. 重启应用

### LLM调用失败

检查：
1. API密钥是否配置
2. API额度是否充足
3. 网络是否能访问API服务

## 许可证

MIT License

