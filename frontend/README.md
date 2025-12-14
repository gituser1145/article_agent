# GEO Studio 前端

基于Vue 3的品牌分析系统前端。

## 技术栈

- **框架**: Vue 3 + Composition API
- **路由**: Vue Router 4
- **状态管理**: Pinia
- **HTTP客户端**: Axios
- **样式**: Tailwind CSS
- **Markdown渲染**: Marked

## 快速开始

### 1. 安装依赖

```bash
npm install
```

### 2. 启动开发服务器

**方式1：使用启动脚本（推荐）**

```bash
./start.sh
```

**方式2：直接运行**

```bash
npm run serve
```

应用将在 `http://localhost:8080` 启动

### 3. 构建生产版本

```bash
npm run build
```

构建产物将输出到 `dist/` 目录

## 项目结构

```
frontend/
├── public/                 # 静态资源
│   └── index.html         # HTML模板
├── src/
│   ├── assets/            # 资源文件
│   │   └── styles/        # 样式文件
│   ├── components/        # 组件（预留）
│   ├── router/            # 路由配置
│   │   └── index.js
│   ├── services/          # API服务
│   │   ├── api.js         # Axios配置
│   │   ├── questionService.js
│   │   ├── taskService.js
│   │   └── reportService.js
│   ├── stores/            # Pinia状态管理
│   │   └── auth.js
│   ├── views/             # 页面组件
│   │   ├── Login.vue      # 登录页
│   │   ├── Register.vue   # 注册页
│   │   ├── Home.vue       # 首页
│   │   ├── Tasks.vue      # 任务列表
│   │   └── Report.vue     # 报告详情
│   ├── App.vue            # 根组件
│   └── main.js            # 入口文件
├── package.json
├── vue.config.js          # Vue CLI配置
├── tailwind.config.js     # Tailwind配置
└── README.md              # 本文件
```

## 功能特性

### 用户认证
- 用户注册
- 用户登录
- JWT Token认证
- 自动登出

### 问题生成
- 关键词输入
- 品牌信息配置
- 智能问题生成
- 问题选择（5个）

### 任务管理
- 创建分析任务
- 查看任务历史
- 任务状态筛选
- 实时进度显示
- 取消待处理任务
- 继续创作（基于已有任务）

### 报告查看
- Markdown格式报告
- 可视化数据展示
- 实时轮询更新
- 报告下载（开发中）

## 路由说明

- `/login` - 登录页
- `/register` - 注册页
- `/` - 首页（问题生成）
- `/tasks` - 任务历史列表
- `/reports/:taskId` - 报告详情页

## API代理配置

开发环境下，所有 `/api/*` 请求会被代理到 `http://localhost:5001`

在 `vue.config.js` 中配置：

```javascript
devServer: {
  proxy: {
    '/api': {
      target: 'http://localhost:5001',
      changeOrigin: true
    }
  }
}
```

## 状态管理

使用Pinia管理全局状态：

### Auth Store

```javascript
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// 登录
await authStore.login(phone, password)

// 注册
await authStore.register(userData)

// 登出
authStore.logout()

// 获取用户信息
const user = authStore.user
const isAuthenticated = authStore.isAuthenticated
```

## 样式说明

### Tailwind CSS

使用Tailwind CSS作为主要样式框架：

```vue
<div class="bg-white rounded-xl shadow-card p-6">
  <!-- 内容 -->
</div>
```

### 自定义样式

在 `src/assets/styles/main.css` 中定义：

- 全局样式
- 滚动条样式
- Markdown样式
- 动画效果

### 主题色

```javascript
colors: {
  brand: '#4d6bfe',
  'brand-light': '#6b82ff',
  'brand-dark': '#3651e5'
}
```

## 组件开发

### 使用Composition API

```vue
<script>
import { ref, computed, onMounted } from 'vue'

export default {
  setup() {
    const count = ref(0)
    const double = computed(() => count.value * 2)
    
    onMounted(() => {
      console.log('Component mounted')
    })
    
    return { count, double }
  }
}
</script>
```

### API调用

```javascript
import questionService from '@/services/questionService'

// 生成问题
const result = await questionService.generateQuestions(keyword, myBrand, competitorBrands)
```

## 开发规范

### 命名规范

- 组件名：PascalCase（如 `LoginForm.vue`）
- 文件名：kebab-case（如 `question-service.js`）
- 变量名：camelCase（如 `taskId`）

### 代码风格

使用ESLint进行代码检查：

```bash
npm run lint
```

## 构建部署

### 开发环境

```bash
npm run serve
```

### 生产构建

```bash
npm run build
```

### 部署建议

1. 将 `dist/` 目录部署到静态服务器
2. 配置Nginx反向代理
3. 修改API地址为生产环境

Nginx配置示例：

```nginx
server {
    listen 80;
    server_name example.com;

    root /path/to/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:5001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 故障排除

### 依赖安装失败

```bash
# 清除缓存
npm cache clean --force

# 删除node_modules重新安装
rm -rf node_modules package-lock.json
npm install
```

### 开发服务器启动失败

检查：
1. 端口8080是否被占用
2. Node.js版本是否符合要求（16+）
3. 后端服务是否启动

### API请求失败

检查：
1. 后端服务是否运行（http://localhost:5001）
2. Token是否过期（重新登录）
3. 网络连接是否正常

## 许可证

MIT License

