"""
FastAPI 应用入口文件

本文件是整个应用的入口点，负责：
1. 创建 FastAPI 应用实例
2. 配置中间件（拦截所有请求）
3. 注册路由（将请求分发到各个端点）
4. 配置异常处理器（统一错误响应格式）
5. 管理应用生命周期（启动/关闭时的数据库初始化和关闭）
"""

import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db, close_db
from app.routers import basics, requests, dependency_injection, crud, responses, middleware_demo

# 配置日志格式：时间戳 [日志级别] 消息内容
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class ProcessTimeMiddleware(BaseHTTPMiddleware):
    """
    自定义中间件：记录每个请求的处理时间

    中间件在路由处理函数执行前后都会运行，可以：
    - 修改请求（添加数据到 request 对象）
    - 修改响应（添加响应头）
    - 记录日志

    继承自 BaseHTTPMiddleware 是 Starlette 提供的标准中间件基类
    """

    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        process_time = time.time() - start
        response.headers["X-Process-Time"] = f"{process_time:.4f}s"
        logger.info(f"{request.method} {request.url.path} - {process_time:.4f}s")
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理器

    使用 @asynccontextmanager 装饰器可以让函数支持 async with 语法，
    相当于在进入时执行 __enter__ 代码，退出时执行 __exit__ 代码

    yield 之前的代码在应用启动时执行（启动事件）
    yield 之后的代码在应用关闭时执行（关闭事件）

    这里用于：
    - 启动时：初始化数据库（创建表）
    - 关闭时：关闭数据库连接
    """
    await init_db()
    logger.info("Database initialized")
    yield
    await close_db()
    logger.info("Database connection closed")


# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.APP_NAME,
    description="""
## 学习路径（从简单到复杂）

| 阶段 | 标签 | 内容 |
|------|------|------|
| L1 入门 | basics | 第一个 API、路径参数 |
| L2 请求响应 | requests | 查询参数、请求体、枚举 |
| L3 核心概念 | di, middleware-demo | 依赖注入、中间件 |
| L4 数据库 | crud | SQLAlchemy ORM 完整 CRUD |
| L5 高级 | responses | HTML响应、JSON响应、异常处理 |
    """,
    version="1.0.0",
    lifespan=lifespan,  # 关联生命周期管理器
)

# 注册中间件：中间件按注册顺序执行，后注册的先执行
# CORS 中间件 - 处理跨域资源共享（CORS）
# allow_origins=["*"] 允许所有来源的跨域请求
# allow_methods=["*"] 允许所有 HTTP 方法
# allow_headers=["*"] 允许所有请求头
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 自定义中间件 - 记录请求处理时间
app.add_middleware(ProcessTimeMiddleware)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    全局异常处理器：捕获 Pydantic 参数校验错误

    当请求参数不符合 Pydantic 模型的校验规则时，
    FastAPI 会自动抛出 RequestValidationError

    @app.exception_handler 装饰器注册全局异常处理器，
    所有未被捕获的 RequestValidationError 都会被这里捕获

    exc.errors() 返回错误列表，每个错误包含：
    - loc: 错误位置（如 ["body", "field_name"]）
    - msg: 错误消息
    - type: 错误类型（如 "missing", "string_too_short"）
    """
    errors = [{"loc": str(e["loc"]), "msg": e["msg"]} for e in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={
            "code": 42201,
            "message": "请求参数校验失败",
            "errors": errors,
        },
    )


# 注册路由：将不同前缀的请求分发到不同的路由模块
# include_router 负责将路由模块中的 @router.get 等装饰器注册到应用中
app.include_router(basics.router)
app.include_router(requests.router)
app.include_router(dependency_injection.router)
app.include_router(middleware_demo.router)
app.include_router(crud.router)
app.include_router(responses.router)


@app.get("/")
async def root():
    """
    根路径端点

    访问 http://127.0.0.1:8000/ 时返回欢迎信息和文档链接
    """
    return {
        "message": "FastAPI 学习项目",
        "docs": "/docs",
        "学习路径": {
            "L1": "/basics",
            "L2": "/requests",
            "L3": "/di, /middleware-demo",
            "L4": "/crud",
            "L5": "/responses",
        },
    }
