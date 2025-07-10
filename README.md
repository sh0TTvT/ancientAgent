# 基于大模型的历史遗迹信息交互平台

一个基于 FastAPI + React + RAGFlow + Ollama 的智能历史遗迹问答和管理平台。

## 项目概述

本平台结合了大模型技术和知识库检索，为用户提供智能的历史遗迹信息查询和交互服务。

### 核心功能

**普通用户功能：**
- 🔐 用户注册登录系统（支持普通用户/管理员角色）
- 🤖 AI智能问答助手（基于RAGFlow知识库，支持流式对话）
- 🔍 历史遗迹搜索功能（按名称/地址/朝代搜索筛选）
- 📱 响应式现代化UI界面

**管理员功能：**
- 📊 数据仪表盘（遗迹数量、地区统计）
- 📝 遗迹信息增删改查管理
- 👥 用户管理功能

### 技术栈

**前端：**
- React 18 + TypeScript + Vite
- Ant Design UI组件库
- Redux Toolkit状态管理
- React Router路由管理
- Axios HTTP客户端

**后端：**
- Python FastAPI框架
- SQLAlchemy ORM
- Pydantic数据验证
- JWT认证系统
- Elasticsearch搜索引擎

**AI服务：**
- RAGFlow知识库管理
- Ollama本地大模型（deepseek-r1:7b）
- 流式对话支持

**数据库：**
- MySQL 8.0主数据库
- Elasticsearch 8.x搜索引擎

**部署：**
- Docker + Docker Compose
- 容器化部署方案

## 环境准备

### 必要组件

1. **Docker & Docker Compose**
   - 用于容器化部署

2. **RAGFlow** (已部署 http://localhost:80)
   - 知识库管理平台
   - 需要创建知识库"历史遗迹"

3. **Ollama** (已部署 deepseek-r1:7b模型)
   - 本地大模型推理服务

4. **MySQL账户**
   - 用户名: root
   - 密码: 123456

## 快速开始

### 1. 启动基础服务

```bash
# 启动所有服务（MySQL, Elasticsearch, 后端, 前端）
docker-compose up -d

# 查看服务状态
docker-compose ps
```

### 2. 初始化数据库

```bash
# 进入MySQL容器
docker-compose exec mysql mysql -u root -p123456

# 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS heritage_platform;
USE heritage_platform;

# 数据库表会通过后端自动创建
```

### 3. 配置RAGFlow知识库

1. 访问 http://localhost:80
2. 创建知识库"历史遗迹"
3. 上传历史遗迹相关文档
4. 创建Chat Assistant并获取配置信息

### 4. 访问应用

- **前端应用:** http://localhost:3000
- **后端API:** http://localhost:8000
- **API文档:** http://localhost:8000/docs
- **RAGFlow:** http://localhost:80

### 5. 测试登录

**管理员账户:**
- 用户名: admin
- 密码: admin123

**普通用户账户:**
- 注册新用户或使用演示数据中的用户

## 开发说明

### 后端开发

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 前端开发

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 项目结构

```
system2.0/
├── backend/                    # Python FastAPI后端
│   ├── app/
│   │   ├── api/               # API路由
│   │   ├── core/              # 核心配置
│   │   ├── models/            # 数据模型
│   │   ├── schemas/           # Pydantic模式
│   │   ├── services/          # 业务逻辑
│   │   └── utils/             # 工具函数
│   ├── sql/                   # SQL脚本
│   ├── main.py               # 应用入口
│   └── requirements.txt      # Python依赖
├── frontend/                  # React前端
│   ├── src/
│   │   ├── components/       # React组件
│   │   ├── pages/            # 页面组件
│   │   ├── services/         # API服务
│   │   ├── store/            # Redux状态管理
│   │   ├── hooks/            # 自定义Hooks
│   │   ├── types/            # TypeScript类型
│   │   └── utils/            # 工具函数
│   └── package.json          # Node.js依赖
├── docker-compose.yml        # Docker编排配置
└── README.md                 # 项目说明
```

### API接口

**认证接口:**
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/register` - 用户注册

**用户接口:**
- `GET /api/v1/users/me` - 获取当前用户信息
- `PUT /api/v1/users/reset-password` - 重置密码

**聊天接口:**
- `POST /api/v1/chat/completions` - AI问答（支持流式）
- `GET /api/v1/chat/sessions` - 获取会话列表
- `POST /api/v1/chat/sessions` - 创建新会话

**遗迹接口:**
- `GET /api/v1/heritage/search` - 搜索遗迹
- `GET /api/v1/heritage/sites/{id}` - 获取遗迹详情

**管理员接口:**
- `GET /api/v1/admin/dashboard/stats` - 仪表盘统计
- `POST /api/v1/admin/heritage/sites` - 创建遗迹
- `PUT /api/v1/admin/heritage/sites/{id}` - 更新遗迹

## 功能特色

### 🎯 智能问答系统
- 基于RAGFlow知识库的专业问答
- 支持流式对话体验
- 提供参考资料和来源
- 上下文理解和多轮对话

### 🔍 高效搜索系统
- Elasticsearch全文搜索
- 多维度筛选（朝代、地域、类型）
- 智能推荐和相似内容

### 📱 现代化界面
- 响应式设计，支持移动端
- Ant Design美观UI
- 暗色/亮色主题切换
- 流畅的用户体验

### 🔒 安全认证系统
- JWT Token认证
- 角色权限控制
- 密码加密存储
- 会话管理

### 📊 管理后台
- 实时数据统计
- 可视化图表
- 批量操作支持
- 数据导入导出

## 常见问题

### Q: 如何重置数据库？
A: 删除MySQL数据卷并重新启动：
```bash
docker-compose down -v
docker-compose up -d
```

### Q: RAGFlow配置错误如何处理？
A: 检查后端配置文件中的RAGFlow API配置，确保URL和密钥正确。

### Q: 前端无法连接后端？
A: 检查后端服务是否正常运行，确认端口配置正确。

### Q: 如何添加新的历史遗迹数据？
A: 使用管理员账户登录，通过管理后台添加或批量导入。

## 开发路线图

### 已完成 ✅
- [x] 项目架构设计
- [x] 后端API开发
- [x] 前端基础框架
- [x] 用户认证系统
- [x] Docker部署配置

### 开发中 🚧
- [ ] 智能问答界面完善
- [ ] 遗迹搜索功能实现
- [ ] 管理员后台开发
- [ ] 移动端适配优化

### 计划中 📋
- [ ] 地图可视化功能
- [ ] 语音问答支持
- [ ] 多语言国际化
- [ ] 性能优化

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 项目地址: [GitHub Repository]
- 问题反馈: [GitHub Issues]

---

**探索千年历史，感受文化传承** 🏛️ 