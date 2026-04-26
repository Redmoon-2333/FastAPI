"""
L3 依赖注入

本模块演示 FastAPI 的依赖注入（Dependency Injection）特性

核心概念：
- Depends()：声明某个参数是依赖，由 FastAPI 自动解析注入
- Annotated：类型注解 + 依赖声明，让代码更清晰
- 子依赖：一个依赖可以依赖另一个依赖
- 类依赖：把参数封装成类，更清晰

为什么要用依赖注入？
1. 代码复用：公共逻辑（数据库会话、认证）集中管理
2. 测试友好：可以 Mock 替换真实实现
3. 职责分离：逻辑和依赖分开管理
"""

from fastapi import APIRouter, Depends, Query
from typing import Annotated

# APIRouter：路由容器
# prefix="/di"：所有端点的前缀
# tags：Swagger UI 中的分类
router = APIRouter(prefix="/di", tags=["L3 依赖注入"])


# --- 函数依赖 ---
def get_db():
    """
    数据库会话依赖（简化版，用于演示）

    实际项目中应该用 app/dependencies.py 中的完整版本
    """
    return {"session": "db_session_1"}


def get_pagination(page: int = 1, page_size: int = 10):
    """
    分页参数依赖（简化版，用于演示）

    依赖函数可以接收参数，FastAPI 会自动从请求中提取
    """
    return {"page": page, "page_size": page_size}


# Annotated[类型, Depends(依赖函数)]
# = 类型是 dict，值由 Depends(get_db) 提供
# 这样在路由函数中直接写 session: SessionDep 即可
SessionDep = Annotated[dict, Depends(get_db)]
PaginationDep = Annotated[dict, Depends(get_pagination)]


@router.get("/users")
async def list_users(session: SessionDep, pagination: PaginationDep):
    """
    函数依赖注入

    session 和 pagination 参数不需要手动调用
    FastAPI 会自动调用 get_db() 和 get_pagination()，将返回值注入

    执行流程：
    1. FastAPI 发现 session: SessionDep
    2. 调用 get_db()，得到 {"session": "db_session_1"}
    3. 注入到 session 参数
    4. 同理处理 pagination
    5. 执行路由函数
    """
    return {
        "session_received": session,
        "pagination_received": pagination,
        "message": "注入成功：依赖函数返回值自动传入",
    }


# --- Header 依赖 ---
def verify_token(x_token: str | None = None):
    """
    验证认证令牌

    Header() 会从 HTTP 请求头中提取 x_token 参数
    如果不传，返回 None
    如果传的值不对，抛出 ValueError
    """
    if x_token is None:
        return None  # 没传令牌
    if x_token != "my-secret-token":
        raise ValueError("令牌验证失败")
    return x_token


TokenDep = Annotated[str | None, Depends(verify_token)]


@router.get("/profile")
async def get_profile(token: TokenDep):
    """
    Header 依赖注入

    令牌从请求头 X-Token 中提取
    不传则 token 为 None，传 "my-secret-token" 则验证通过
    """
    return {
        "token": token,
        "message": "Header 依赖注入：X-Token: my-secret-token（不传则 token 为 None）",
    }


# --- 子依赖（依赖链）---
def verify_admin(token: str | None = Depends(verify_token)):
    """
    子依赖：先验证 token，再验证 admin 权限

    Depends(verify_token) 表示依赖另一个依赖
    FastAPI 会先执行 verify_token，再执行 verify_admin

    执行顺序：
    1. verify_token(x_token) → token 值
    2. verify_admin(token=上一步结果) → admin 值
    """
    if token is None:
        raise ValueError("需要认证")
    if token != "admin-token":
        raise ValueError("需要管理员权限")
    return token


AdminDep = Annotated[str, Depends(verify_admin)]


@router.get("/admin")
async def get_admin(admin: AdminDep):
    """
    子依赖示例

    admin 参数来自 verify_admin() 的返回值
    而 verify_admin() 又依赖 verify_token()
    这就是依赖链
    """
    return {"token": admin, "message": "子依赖：先验证 token 再验证 admin 权限"}


# --- 类依赖 ---
class Pagination:
    """
    分页参数类

    为什么用类？
    1. 可以封装多个参数（page, page_size）
    2. 可以添加计算属性（offset）
    3. 代码更清晰，IDE 支持更好
    """

    def __init__(
        self,
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=10, ge=1, le=100),
    ):
        self.page = page
        self.page_size = page_size
        # 计算偏移量：第1页 offset=0，第2页 offset=10
        self.offset = (self.page - 1) * self.page_size


PaginationClassDep = Annotated[Pagination, Depends()]


@router.get("/items")
async def list_items(pagination: PaginationClassDep):
    """
    类依赖注入

    pagination 是 Pagination 类的实例
    类的 __init__ 参数由 FastAPI 自动从请求中提取
    """
    return {
        "page": pagination.page,
        "page_size": pagination.page_size,
        "offset": pagination.offset,
        "message": "类依赖：参数封装为类",
    }
