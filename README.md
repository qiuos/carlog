# CarLog - 车辆保养档案管理

数字化车辆保养记录管理系统，支持发票 OCR 识别、AI 智能解析、保养提醒和费用统计。

## 功能

- **车辆管理** - 多车辆档案，支持品牌、型号、车牌、里程等信息维护
- **保养记录** - 上传发票图片，AI 自动识别提取保养数据
- **保养提醒** - 按时间 / 里程 / 混合模式设置提醒
- **统计分析** - 费用趋势、里程变化、类型分布可视化图表
- **系统管理** - 用户管理、LLM 配置、SMTP 配置

## 技术栈

| 层 | 技术 |
|------|------|
| 前端 | Vue 3 + Vuetify 3 + ECharts |
| 后端 | FastAPI + SQLAlchemy + SQLite |
| AI | PaddleOCR + LLM（Qwen2.5） |
| 部署 | Docker Compose + Nginx |

## 快速开始（推荐 Docker Compose）

### 1. 克隆项目

```bash
git clone <repo-url>
cd carlog
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，至少修改以下项：

```env
JWT_SECRET=your-random-secret-key
ADMIN_PASSWORD=your-admin-password
```

### 3. 一键启动

```bash
docker compose up -d --build
```

### 4. 访问

打开浏览器访问 `http://localhost`，使用 `.env` 中配置的管理员账号登录（默认 `admin / admin123`）。

## 环境变量说明

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `JWT_SECRET` | JWT 签名密钥，生产环境务必修改 | `your-secret-key-change-in-production` |
| `JWT_EXPIRE_HOURS` | Token 有效期（小时） | `168` |
| `ADMIN_USERNAME` | 初始管理员用户名 | `admin` |
| `ADMIN_PASSWORD` | 初始管理员密码 | `admin123` |
| `LLM_API_BASE` | LLM API 地址 | `http://localhost:11434/v1` |
| `LLM_MODEL` | LLM 模型名称 | `qwen2.5:7b` |
| `SMTP_HOST` | SMTP 服务器地址 | - |
| `SMTP_PORT` | SMTP 端口 | `587` |

## 目录结构

```
carlog/
├── frontend/          # Vue 3 前端
│   ├── src/
│   │   ├── views/     # 页面组件
│   │   ├── stores/    # Pinia 状态管理
│   │   ├── api/       # API 请求层
│   │   └── router/    # 路由配置
│   └── Dockerfile
├── backend/           # FastAPI 后端
│   ├── app/
│   │   ├── routers/   # API 路由
│   │   ├── models/    # 数据库模型
│   │   └── schemas/   # Pydantic 模型
│   └── Dockerfile
├── docker-compose.yml
└── .env.example
```

## 常用命令

```bash
# 启动
docker compose up -d --build

# 查看日志
docker compose logs -f

# 停止
docker compose down

# 仅重建前端
docker compose up -d --build frontend
```
