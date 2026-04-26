"""
数据库连接和会话管理模块

使用 SQLAlchemy 2.0 异步引擎，支持 SQLite 数据库

核心概念：
- Engine（引擎）：管理与数据库的连接，负责建立 TCP 连接、发送 SQL
- Session（会话）：代表一次数据库操作上下文，负责事务管理
- async_sessionmaker：会话工厂，创建异步会话
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

# create_async_engine：创建异步引擎
# sqlite+aiosqlite:// 是 SQLite 的异步驱动 URL
# echo=True：在 DEBUG 模式下打印所有 SQL 语句，方便调试
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
)

# async_sessionmaker：会话工厂
# bind=engine：绑定到刚才创建的引擎
# class_=AsyncSession：使用异步会话类型
# expire_on_commit=False：提交后不使对象过期，
#   这样提交后访问对象属性不会触发新的数据库查询
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """
    SQLAlchemy 的声明式基类

    所有 ORM 模型类都要继承它，Base.metadata 可以存储所有模型的信息
    用于自动创建表结构（create_all）
    """
    pass


async def init_db() -> None:
    """
    初始化数据库：创建所有表

    在应用启动时调用（见 main.py 的 lifespan）
    Base.metadata.create_all 会根据所有继承 Base 的模型类
    自动创建对应的表结构（如果表不存在）
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """
    关闭数据库连接

    在应用关闭时调用（见 main.py 的 lifespan）
    释放所有数据库连接资源，避免连接泄漏
    """
    await engine.dispose()
