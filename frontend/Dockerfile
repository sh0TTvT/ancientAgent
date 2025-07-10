# 基于大模型的历史遗迹信息交互平台 - 前端Dockerfile

# 使用Node.js官方镜像 (Node 20以支持最新依赖)
FROM node:20-alpine

# 设置工作目录
WORKDIR /app

# 配置npm使用国内镜像源
RUN npm config set registry https://registry.npmmirror.com

# 复制package文件
COPY package*.json ./

# 安装依赖
RUN npm install --registry https://registry.npmmirror.com

# 复制源代码
COPY . .

# 暴露端口
EXPOSE 3000

# 启动开发服务器
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"] 