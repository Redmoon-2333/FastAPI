"""
依赖注入模块

依赖注入是 FastAPI 的核心特性，让代码更整洁、复用性更高、测试更方便

核心概念：
- Depends()：声明某个参数是依赖，由 FastAPI 自动解析注入
- Annotated：类型注解 + 依赖声明，让代码更清晰
- yield：依赖中的清理逻辑，在请求结束后执行
"""

from fastapi import Depends, Query, Header
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from app.database import async_session_factory


async def get_db() -> AsyncSession:
    """
    数据库会话依赖

    使用 yield 模式：
    - yield 之前：创建会话，返回给路由函数使用
    - yield 之后（finally）：无论成功失败，都关闭会话

    为什么用 try-except？
    - 成功时：自动 commit（提交事务）
    - 失败时：自动 rollback（回滚事务），然后抛出异常
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Annotated[AsyncSession, Depends(get_db)]
# = 类型是 AsyncSession，值由 Depends(get_db) 提供
# 这样在路由函数中直接写 db: SessionDep 即可
SessionDep = Annotated[AsyncSession, Depends(get_db)]


class PaginationParams:
    """
    分页参数类

    为什么用类而不是函数？
    - 可以封装多个参数（page, page_size）
    - 可以添加计算属性（offset）
    - 更清晰，IDE 支持更好
    """

    def __init__(
        self,
        page: int = Query(default=1, ge=1, description="页码"),
        page_size: int = Query(default=10, ge=1, le=100, description="每页数量"),
    ):
        self.page = page
        self.page_size = page_size

    @property
    def offset(self) -> int:
        """
        计算偏移量

        offset = (当前页 - 1) × 每页数量
        例如：第1页 offset=0，第2页 offset=10
        """
        return (self.page - 1) * self.page_size


PaginationDep = Annotated[PaginationParams, Depends()]


async def get_token_header(x_token: str | None = Header(default=None, description="认证令牌")):
    """
    从 HTTP Header 中提取认证令牌

    Header()：从请求头中提取参数，default=None 表示可以不传
    返回 None 表示没传令牌，路由函数可以据此判断是否登录
    """
    if x_token is None:
        return None
    if x_token != "secret-token":
        raise ValueError("无效的认证令牌")
    return x_token


TokenDep = Annotated[str | None, Depends(get_token_header)]
