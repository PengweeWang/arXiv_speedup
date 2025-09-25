# arXiv_speedup

## 项目简介

arXiv_speedup 是一个用于加速下载 arXiv 论文 PDF 的代理服务，包含后端 FastAPI 服务和美观的前端页面。用户可通过输入 arXiv 链接或论文 ID，快速获取论文信息并加速下载 PDF 文件。

## 目录结构

```
arXiv_speedup/
├── README.md
├── server/
│   ├── Dockerfile
│   ├── proxy.py
│   └── requirements.txt
└── web/
    ├── favicon.png
    └── index.html
```

## 功能说明

- **后端 API (FastAPI)**
  - `/proxy/arxiv/pdf/{arxiv_id}`：代理下载 arXiv PDF，支持自定义文件名。
  - `/health`：健康检查接口。
  - 根路径 `/`：服务信息展示。

- **前端页面**
  - 输入 arXiv 链接或论文 ID，自动解析并获取论文标题、年份。
  - 一键加速下载 PDF，文件名自动优化。
  - 现代化 UI，支持移动端。

## 快速开始

### 1. 后端部署

#### 本地运行

1. 安装依赖

   ```pwsh
   cd server
   pip install -r requirements.txt
   ```

2. 启动服务

   ```pwsh
   uvicorn proxy:app --host 0.0.0.0 --port 5000 --workers 4
   ```

#### Docker 部署

1. 构建镜像

   ```pwsh
   cd server
   docker build -t arxiv-speedup .
   ```

2. 运行容器

   ```pwsh
   docker run -d -p 5000:5000 arxiv-speedup
   ```

### 2. 前端使用

直接用浏览器打开 index.html，输入 arXiv 链接或 ID，按提示操作即可。

> 默认代理接口地址为 `/proxy/arxiv/pdf/{arxiv_id}`，如需跨域或公网访问，请自行配置后端服务地址。

## API 示例

- 下载论文 PDF：

  ```
  GET /proxy/arxiv/pdf/1706.03762
  ```

- 自定义文件名下载：

  ```
  GET /proxy/arxiv/pdf/1706.03762?custom_filename=Attention_is_All_You_Need_2017.pdf
  ```

## 依赖说明

- FastAPI
- Uvicorn
- Requests
- python-multipart

详见 requirements.txt。

## 贡献与许可

欢迎提交 issue 或 PR 改进本项目。  
本项目遵循 MIT 许可证。