"""
ORM 模型定义模块

使用 SQLAlchemy 2.0 声明式语法定义数据库表结构

核心概念：
- Mapped[T]：声明列的类型，类型注解
- mapped_column()：定义列的详细属性（主键、默认值、外键等）
- relationship()：定义表间关联（一对多、多对多等）
"""

from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.database import Base


class User(Base):
    """
    用户模型

    继承自 Base，SQLAlchemy 会自动将其映射到数据库的 users 表
    """
    __tablename__ = "users"  # 数据库表名

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # primary_key=True：主键，自动递增

    name: Mapped[str] = mapped_column(String(50), nullable=False)
    # nullable=False：NOT NULL 约束

    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    # unique=True：唯一约束，该字段不能重复

    age: Mapped[int] = mapped_column(Integer, default=0)
    # default=0：当不指定时，默认值为 0

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    # server_default=func.now()：数据库服务器端默认值，自动设为当前时间

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    # onupdate=func.now()：每次更新时自动刷新为当前时间

    # relationship：建立与 Post 模型的一对多关系
    # back_populates="author"：在 Post 模型中通过 author 属性反向引用
    # lazy="selectin"：懒加载策略，访问 posts 时自动发一条 IN 查询
    posts: Mapped[list["Post"]] = relationship(back_populates="author", lazy="selectin")


class Post(Base):
    """
    文章模型

    通过外键 author_id 关联到 User 模型
    """
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(String(2000), nullable=False)

    # ForeignKey：外键约束，author_id 必须引用 users 表的 id
    # nullable=False：每篇文章必须有一个作者
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # relationship：建立与 User 模型的多对一关系
    # back_populates="posts"：在 User 模型中通过 posts 属性反向引用
    author: Mapped["User"] = relationship(back_populates="posts")
