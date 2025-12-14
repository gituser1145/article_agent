# GEO Studio - 品牌分析系统

基于MySQL任务队列的品牌分析系统，支持多模型LLM分析和GEO-STREAM五维评估框架。

## 项目概述

GEO Studio是一个现代化的品牌分析系统，旨在帮助企业和个人进行深入的品牌竞争分析。系统采用先进的架构设计，使用MySQL任务表替代传统的Redis+RabbitMQ方案，降低了系统复杂度，提高了可维护性。

### 核心功能

- ✅ **智能问题生成**: 基于关键词自动生成30-40个高质量分析问题
- ✅ **多模型分析**: 支持DeepSeek、Kimi、豆包、通义千问、腾讯混元等多个LLM模型
- ✅ **GEO-STREAM五维分析**: 语义结构化、时间相关性、可信源验证、用户共鸣、内容一致性
- ✅ **品牌竞争分析**: 品牌提及、情感分析、竞争力评估
- ✅ **可视化报告**: Markdown格式报告 + 数据可视化
- ✅ **任务历史**: 查看所有历史任务和进度
- ✅ **继续创作**: 基于已有任务快速创建新分析

### 技术特点

- **异步任务系统**: 基于MySQL的任务表，3个Worker线程并发处理
- **实时进度追踪**: 任务状态、进度、日志完整记录
- **用户认证**: JWT Token认证，安全可靠
- **现代化UI**: Vue 3 + Tailwind CSS，响应式设计
- **RESTful API**: 规范的API设计，易于扩展

## 系统架构

```
┌─────────────────┐
│   Frontend      │
│   (Vue 3)       │
└────────┬────────┘
         │ HTTP/REST
┌────────▼────────┐
│   Backend       │
│   (Flask)       │
├─────────────────┤
│  Task Manager   │
│  (3 Workers)    │
├─────────────────┤
│  LLM Services   │
│  (Multi-Model)  │
└────────┬────────┘
         │
┌────────▼────────┐
│     MySQL       │
│  (任务表设计)    │
└─────────────────┘
```

### 核心设计

1. **任务调度系统**: 使用MySQL任务表替代Redis，Worker线程轮询处理
2. **数据库表设计**:
   - `geo_users`: 用户表
   - `geo_main_tasks`: 主任务表（存储任务配置和整体进度）
   - `geo_sub_tasks`: 子任务表（存储具体的分析和聚合任务）
   - `geo_reports`: 报告表（存储最终生成的Markdown报告和JSON数据）

3. **异步处理流程**:
   ```
   用户提交任务 → 创建任务记录 → Worker获取任务 → 
   执行分析 → 更新进度 → 生成报告 → 保存结果
   ```

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- MySQL 5.7+

### 安装步骤

#### 1. 克隆项目

```bash
git clone <repository-url>
cd geo-studio
```

#### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（注意：文件名是env.example，没有点号前缀）
cp env.example .env
# 编辑.env文件，配置数据库和API密钥

# 启动后端服务
./start.sh  # 或 python app.py
```

后端将在 `http://localhost:5001` 启动

#### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
./start.sh  # 或 npm run serve
```

前端将在 `http://localhost:8080` 启动

### 数据库配置

在后端 `.env` 文件中配置MySQL连接：

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=geo_studio
```

数据库表会自动创建。

### API密钥配置

在后端 `.env` 文件中配置LLM API密钥：

```env
DEEPSEEK_API_KEY=your-key
BAILIAN_API_KEY=your-key
HUOSHANFANGZHOU_API_KEY=your-key
TENCENT_API_KEY=your-key
```

## 使用指南

### 1. 注册/登录

访问 `http://localhost:8080` 注册账号或登录。

### 2. 生成问题

1. 输入关键词（如：生发洗发水）
2. 输入我的品牌和竞品品牌（可选）
3. 点击"生成问题"
4. 选择5个关心的问题

### 3. 创建分析任务

1. 选择5个问题后点击"开始分析"
2. 系统自动创建任务并开始处理
3. 跳转到报告页面查看实时进度

### 4. 查看报告

1. 任务完成后查看Markdown格式报告
2. 浏览可视化数据和品牌分析结果
3. 可以"继续创作"基于当前任务创建新分析

### 5. 任务历史

1. 点击"任务历史"查看所有任务
2. 筛选不同状态的任务
3. 查看任务详情和报告
4. 取消待处理任务

## 项目结构

```
geo-studio/
├── backend/                    # 后端目录
│   ├── api/                   # API路由
│   │   ├── auth.py           # 认证API
│   │   ├── questions.py      # 问题生成API
│   │   ├── tasks.py          # 任务管理API
│   │   └── reports.py        # 报告API
│   ├── logs/                  # 日志目录
│   ├── static/                # 静态文件
│   ├── app.py                 # Flask应用入口
│   ├── config.py              # 配置管理
│   ├── models.py              # 数据库模型
│   ├── logger.py              # 日志配置
│   ├── llm_service.py         # LLM服务
│   ├── task_manager.py        # 任务管理器
│   ├── task_processor.py      # 任务处理器
│   ├── requirements.txt       # Python依赖
│   ├── start.sh              # 启动脚本
│   └── README.md             # 后端文档
├── frontend/                   # 前端目录
│   ├── public/               # 公共资源
│   ├── src/
│   │   ├── assets/          # 资源文件
│   │   ├── components/      # 组件
│   │   ├── router/          # 路由配置
│   │   ├── services/        # API服务
│   │   ├── stores/          # 状态管理
│   │   ├── views/           # 页面组件
│   │   ├── App.vue          # 根组件
│   │   └── main.js          # 入口文件
│   ├── package.json
│   ├── start.sh             # 启动脚本
│   └── README.md            # 前端文档
├── old/                       # 旧项目参考
└── README.md                  # 本文件
```

## API文档

详细的API文档请查看 [后端README](backend/README.md)

主要接口：

- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `POST /api/questions/generate` - 生成问题
- `POST /api/tasks/create` - 创建任务
- `GET /api/tasks/{id}/status` - 查询任务状态
- `GET /api/tasks/list` - 任务列表
- `POST /api/tasks/{id}/retry` - 继续创作
- `GET /api/reports/{id}` - 获取报告

## 开发说明

### 后端开发

```bash
cd backend
source venv/bin/activate
python app.py
```

- 修改代码后自动重载（DEBUG模式）
- 查看日志：`tail -f logs/app.log`
- Worker线程数量在 `app.py` 中配置

### 前端开发

```bash
cd frontend
npm run serve
```

- 热重载开发
- ESLint代码检查
- Tailwind CSS样式

### 添加新功能

1. **新增API接口**: 在 `backend/api/` 中创建新的蓝图
2. **新增页面**: 在 `frontend/src/views/` 中创建Vue组件
3. **新增服务**: 在 `frontend/src/services/` 中添加API调用

## 部署

### 生产环境部署

#### 后端部署

```bash
# 使用Gunicorn
cd backend
gunicorn -w 4 -b 0.0.0.0:5001 app:app

# 或使用uWSGI
uwsgi --http :5001 --wsgi-file app.py --callable app
```

#### 前端部署

```bash
cd frontend
npm run build
# 将 dist/ 目录部署到Nginx或其他静态服务器
```


#### Nginx配置

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端API
    location /api {
        proxy_pass http://localhost:5001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Docker部署（可选）

待完善...

## 性能优化

- **数据库连接池**: 10个连接，自动回收
- **Worker并发**: 3个线程并发处理任务
- **任务轮询**: 5秒间隔，避免频繁查询
- **日志异步**: 使用Loguru异步写入
- **前端优化**: 代码分割、懒加载

## 故障排除

### 后端问题

1. **数据库连接失败**: 检查MySQL服务和配置
2. **Worker不工作**: 查看 `logs/app.log` 日志
3. **LLM调用失败**: 检查API密钥和余额

### 前端问题

1. **API请求失败**: 确认后端服务运行
2. **登录失败**: 检查Token是否过期
3. **页面白屏**: 查看浏览器控制台错误

## 项目对比

### vs 旧项目

| 特性 | 旧项目 | 新项目 |
|------|--------|--------|
| 任务队列 | Redis + RQ | MySQL + Worker线程 |
| 复杂度 | 高（需要Redis） | 低（只需MySQL） |
| 任务历史 | 无 | 完整支持 |
| 继续创作 | 无 | 支持 |
| 并发处理 | Worker进程 | Worker线程 |
| 部署难度 | 高 | 低 |

## 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork项目
2. 创建功能分支
3. 提交代码
4. 发起Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交Issue或联系项目维护者。

---

**GEO Studio** - 让品牌分析更简单 🚀

