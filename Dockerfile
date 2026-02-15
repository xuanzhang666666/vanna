FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件（需要README.md用于flit构建）
COPY pyproject.toml .
COPY README.md .
COPY src/vanna ./src/vanna

# 安装Python依赖
RUN pip install --no-cache-dir -e ".[servers,sqlite,anthropic]"

# 复制应用代码
COPY app.py .
COPY init_db.py .

# 创建数据目录并初始化数据库
RUN mkdir -p /app/data /app/vanna_data && \
    python init_db.py

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["python", "app.py"]
