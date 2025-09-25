from fastapi import FastAPI, Path, HTTPException, status
from fastapi import Query
from fastapi.responses import StreamingResponse
import requests
import re
import asyncio
from typing import Optional

app = FastAPI(title="Web Proxy Server", description="A proxy server")



# 自定义User-Agent，模拟浏览器请求
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'

@app.get("/health", summary="Health check endpoint", tags=["system"])
async def health_check():
    """Check if the service is running"""
    return {"status": "healthy", "service": "arxiv-pdf-proxy"}


# arXiv论文ID的正则表达式模式
ARXIV_ID_PATTERN = re.compile(r'^\d+\.\d+|[\w-]+/\d+$')
# arXiv的PDF基础URL
ARXIV_PDF_BASE_URL = 'https://arxiv.org/pdf/'

@app.get("/proxy/arxiv/pdf/{arxiv_id}", 
         summary="Proxy arXiv PDF download", 
         tags=["proxy"],
         responses={
             200: {
                 "description": "Return the PDF file",
                 "content": {"application/pdf": {}}
             },
             400: {"description": "Invalid arXiv ID format"},
             404: {"description": "PDF not found or not a PDF file"},
             504: {"description": "Request to arXiv timed out"},
             500: {"description": "Server error while fetching PDF"}
         })
async def proxy_arxiv_pdf(
    arxiv_id: str = Path(..., description="arXiv paper ID (e.g., 1706.03762 or hep-th/9901001)"),
    custom_filename: Optional[str] = Query(None, description="Custom filename for download (without .pdf)")
):
    """
    Proxy to download PDF files from arXiv.
    Returns the PDF content as a stream.
    """
    # 验证arXiv ID的格式
    if not ARXIV_ID_PATTERN.match(arxiv_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid arXiv ID format. Expected format like '1706.03762' or 'hep-th/9901001'"
        )
    
    # 构建完整的PDF URL
    pdf_url = f"{ARXIV_PDF_BASE_URL}{arxiv_id}.pdf"
    
    try:
        # 发送请求获取PDF文件
        headers = {'User-Agent': USER_AGENT}
        
        # 使用requests同步请求，包装为异步
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None, 
            lambda: requests.get(pdf_url, headers=headers, stream=True, timeout=10)
        )
        
        # 检查请求是否成功
        if response.status_code != 200:
            response.close()
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Failed to fetch PDF from arXiv. Status code: {response.status_code}"
            )
        
        # 检查返回的内容是否为PDF
        content_type = response.headers.get('Content-Type', '')
        if 'application/pdf' not in content_type:
            response.close()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="The requested resource is not a PDF file"
            )
        
        # 定义生成器函数来流式传输PDF内容
        def generate():
            try:
                for chunk in response.iter_content(chunk_size=1024*16):  # 16KB chunks
                    if chunk:
                        yield chunk
            finally:
                response.close()
        
        final_filename = f"{arxiv_id}.pdf"
                
        if custom_filename:
            final_filename = f"{custom_filename}.pdf" if not custom_filename.endswith(".pdf") else custom_filename
        
        # 返回PDF内容给客户端
        return StreamingResponse(
            generate(),
            media_type='application/pdf',
            headers={
                'Content-Disposition': f'attachment; filename="{final_filename}"',
                'Cache-Control': 'public, max-age=86400'  # 缓存1天
            }
        )
        
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Request to arXiv timed out"
        )
    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching PDF: {str(e)}"
        )

@app.get("/", summary="Root endpoint", tags=["system"])
async def root():
    """Root endpoint with service information"""
    return {
        "service": "Proxy Server",
        "version": "1.0.0",
        "documentation": "/docs",
        "usage": "/proxy/arxiv/pdf/{arxiv_id}"
    }
