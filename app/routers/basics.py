"""
L1 入门：创建你的第一个 API

本模块演示 FastAPI 的最基础用法：
1. 创建 FastAPI 实例
2. 定义路由（路径操作）
3. 路径参数
"""

from fastapi import APIRouter

# APIRouter：路由容器，用于将多个端点组织在一起
# prefix="/basics"：该路由下所有端点的前缀都是 /basics
# tags=["L1 入门"]：在 Swagger UI 中显示的分类标签
router = APIRouter(prefix="/basics", tags=["L1 入门"])


@router.get("/")
async def root():
    """
    最简单的端点：返回固定消息

    访问 http://127.0.0.1:8000/basics/ 时触发
    """
    return {"message": "Hello World"}


@router.get("/hello/{name}")
async def say_hello(name: str):
    """
    路径参数端点

    {name} 是 URL 中的动态部分，称为路径参数
    FastAPI 会自动将其作为函数参数传入

    例如：访问 /hello/张三 时，name="张三"
    """
    return {"message": f"Hello {name}"}
