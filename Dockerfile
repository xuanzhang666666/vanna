FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY pyproject.toml .
COPY README.md .
COPY src/vanna ./src/vanna

# 安装Python依赖（包含MySQL支持）
RUN pip install --no-cache-dir -e ".[servers,mysql,anthropic]"

# 复制应用代码
COPY app.py .
COPY app_mysql.py .
COPY init_db.py .

# 创建数据目录
RUN mkdir -p /app/data /app/vanna_data

# 暴露端口
EXPOSE 8000

# 启动命令（默认使用SQLite版本）
# 使用 app_mysql.py 启动MySQL版本
CMD ["python", "app.py"]
