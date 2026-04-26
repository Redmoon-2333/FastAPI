"""
L3 中间件演示

本模块演示 FastAPI 中间件的使用

中间件：请求/响应的拦截器，在路由处理函数执行前后运行
中间件在 main.py 中通过 app.add_middleware() 注册

核心概念：
- 中间件拦截所有请求/响应
- call_next(request) 继续往下传递请求
- 可以修改响应（如添加响应头）
"""

from fastapi import APIRouter, Request

# APIRouter：路由容器
# prefix="/middleware-demo"：所有端点的前缀
router = APIRouter(prefix="/middleware-demo", tags=["L3 中间件"])


@router.get("/slow")
async def slow_endpoint():
    """
    慢接口：模拟耗时操作

    访问此端点，中间件会记录处理时间
    """
    import asyncio
    await asyncio.sleep(1)
    return {"message": "慢接口，耗时 1 秒"}


@router.get("/fast")
async def fast_endpoint():
    """快接口：立即返回"""
    return {"message": "快接口"}


@router.get("/header")
async def check_header(request: Request):
    """
    检查 X-Process-Time 响应头

    X-Process-Time 头由 main.py 中注册的 ProcessTimeMiddleware 添加
    通过 request.headers.get() 获取响应头
    """
    process_time = request.headers.get("X-Process-Time", "N/A")
    return {
        "process_time": process_time,
        "message": "X-Process-Time 头由中间件自动添加",
    }
