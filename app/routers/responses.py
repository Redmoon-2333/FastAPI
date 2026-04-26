"""
L5 高级特性：响应与异常处理

本模块演示：
1. 多种响应类型（HTML、JSON、纯文本）
2. Jinja2 模板渲染
3. HTTPException 异常处理
4. 统一响应格式

前置知识：L1-L4（路由、参数、依赖注入、数据库）
"""

from fastapi import APIRouter, Request, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.templating import Jinja2Templates
from app.exceptions import NotFoundException

# APIRouter：路由容器
# prefix="/responses"：所有端点的前缀
router = APIRouter(prefix="/responses", tags=["L5 高级"])

# Jinja2Templates：模板渲染器
# directory="templates"：模板文件所在的目录
templates = Jinja2Templates(directory="templates")


# ============================================================
# HTML 响应
# ============================================================

@router.get("/html-inline", response_class=HTMLResponse)
async def html_inline():
    """
    HTML 响应（内联方式）

    response_class=HTMLResponse：
    - 告诉 FastAPI 返回 text/html Content-Type
    - 直接返回 HTML 字符串即可
    """
    return """
    <html>
        <head><title>FastAPI HTML</title></head>
        <body>
            <h1>HTML 响应演示</h1>
            <p>直接在代码中返回 HTML 字符串</p>
        </body>
    </html>
    """


@router.get("/html-template", response_class=HTMLResponse)
async def html_template(request: Request):
    """
    HTML 响应（模板方式）

    TemplateResponse：
    - 第一个参数：模板文件名（在 templates/ 目录下）
    - 第二个参数：request 对象（Jinja2 必须）
    - 第三个参数：模板变量字典

    模板中用 {{ variable }} 输出变量
    用 {% for item in items %} {% endfor %} 循环
    """
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "FastAPI 模板渲染", "items": ["Python", "FastAPI", "SQLAlchemy"]},
    )


# ============================================================
# JSON 响应
# ============================================================

@router.get("/json-custom")
async def json_custom():
    """
    JSON 响应（自定义）

    JSONResponse：
    - content：JSON 内容（字典）
    - status_code：HTTP 状态码（默认 200，这里设为 201）
    - headers：自定义响应头

    什么时候用 JSONResponse？
    - 需要自定义状态码（非 200）
    - 需要添加自定义响应头
    - 需要精细控制响应内容
    """
    return JSONResponse(
        content={"message": "自定义 JSON 响应"},
        status_code=201,
        headers={"X-Custom-Header": "custom-value"},
    )


@router.get("/plain-text", response_class=PlainTextResponse)
async def plain_text():
    """
    纯文本响应

    response_class=PlainTextResponse：
    - Content-Type 是 text/plain
    - 直接返回字符串
    """
    return "这是纯文本响应内容"


# ============================================================
# 统一响应格式
# ============================================================

def success_response(data=None, message: str = "success") -> dict:
    """
    统一成功响应格式

    为什么需要统一格式？
    - 前端可以统一处理所有响应
    - code=0 表示成功，非 0 表示失败
    - timestamp 方便排查问题

    返回格式：
    {
        "code": 0,
        "message": "success",
        "data": {...},
    }
    """
    return {
        "code": 0,
        "message": message,
        "data": data,
    }


@router.get("/unified-response")
async def unified_response():
    """统一响应格式示例"""
    return success_response(data={"name": "张三", "role": "管理员"}, message="查询成功")


# ============================================================
# HTTPException 异常处理
# ============================================================

@router.get("/http-exception-404")
async def trigger_404():
    """
    HTTPException 404 示例

    HTTPException：
    - status_code：HTTP 状态码
    - detail：错误详情
    - headers：（可选）自定义响应头

    常见状态码：
    - 400：请求参数错误
    - 401：未认证
    - 403：无权限
    - 404：资源不存在
    - 422：校验失败
    """
    raise NotFoundException(detail="演示：这是一个 404 错误")


@router.get("/http-exception-400")
async def trigger_400():
    """
    HTTPException 400 示例

    直接使用 HTTPException 而不是自定义异常类
    """
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="演示：这是一个 400 错误",
        headers={"X-Error-Code": "CUSTOM_400"},
    )


@router.get("/trigger-not-found")
async def trigger_not_found():
    """抛出 NotFoundException（已在 app/exceptions.py 定义）"""
    raise NotFoundException(detail="资源不存在，请检查 ID 是否正确")
