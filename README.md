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

## 快速开始

### 方式一：使用预构建镜像（推荐）

1. 创建 `docker-compose.yml` 和 `.env`：

```bash
mkdir carlog && cd carlog

cat > docker-compose.yml << 'EOF'
services:
  frontend:
    image: ghcr.io/qiuos/carlog/frontend:latest
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

  backend:
    image: ghcr.io/qiuos/carlog/backend:latest
    env_file: .env
    volumes:
      - ./data:/app/data
    restart: unless-stopped
EOF

curl -o .env.example https://raw.githubusercontent.com/qiuos/carlog/main/.env.example
cp .env.example .env
```

2. 修改配置并启动：

```bash
# 编辑 .env，至少修改 JWT_SECRET 和 ADMIN_PASSWORD
vim .env

docker compose up -d
```

3. 访问 `http://localhost`，使用管理员账号登录。

### 方式二：源码构建

```bash
git clone https://github.com/qiuos/carlog.git
cd carlog
cp .env.example .env
# 编辑 .env
docker compose up -d --build
```

## Docker 镜像

镜像托管在 GitHub Container Registry，随 Git 标签自动构建：

| 镜像 | 地址 |
|------|------|
| 前端 | `ghcr.io/qiuos/carlog/frontend:latest` |
| 后端 | `ghcr.io/qiuos/carlog/backend:latest` |

版本标签格式：`v0.0.1` -> 镜像 tag `0.0.1` / `0.0` / `latest`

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
├── .github/workflows/ # CI/CD
├── docker-compose.yml
└── .env.example
```

## 常用命令

```bash
# 启动
docker compose up -d

# 查看日志
docker compose logs -f

# 停止
docker compose down

# 拉取最新镜像
docker compose pull && docker compose up -d
```

## License

MIT
