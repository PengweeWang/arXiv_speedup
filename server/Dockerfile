FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV PORT=5000
ENV UVICORN_WORKERS=4
ENV UVICORN_HOST=0.0.0.0

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY proxy.py .

# 暴露端口
EXPOSE $PORT

# 启动命令 - 使用uvicorn作为ASGI服务器
CMD ["sh", "-c", "uvicorn proxy:app --host $UVICORN_HOST --port $PORT --workers $UVICORN_WORKERS"]
