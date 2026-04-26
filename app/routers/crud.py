"""
L4 数据库 CRUD 实战

本模块演示使用 SQLAlchemy 进行数据库增删改查操作

前置知识：L1-L3（路由、参数、依赖注入）

核心概念：
- SessionDep：数据库会话依赖注入
- select()：查询语句（SQLAlchemy 2.0 风格）
- db.add() / db.flush() / db.refresh()：创建数据
- db.get()：按 ID 查询
- db.delete()：删除数据
- func.count() / func.avg()：聚合函数
- .where() / .order_by() / .offset() / .limit()：查询条件
"""

from fastapi import APIRouter, Query
from sqlalchemy import select, func, delete, and_
from typing import Annotated, Optional
from app.dependencies import SessionDep, PaginationDep
from app.models import User, Post
from app.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    PostCreate,
    PostUpdate,
    PostResponse,
    PaginatedResponse,
)

# APIRouter：路由容器
# prefix="/crud"：所有端点的前缀
router = APIRouter(prefix="/crud", tags=["L4 数据库 CRUD"])


# ============================================================
# User CRUD
# ============================================================

@router.post("/users", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate, db: SessionDep):
    """
    Create：创建用户

    流程：
    1. 创建 User 模型实例（内存中）
    2. db.add(user)：添加到会话（未写入数据库）
    3. db.flush()：写入数据库，获取自增 ID
    4. db.refresh(user)：刷新对象（获取 server_default 的值如 created_at）
    """
    user = User(name=user_data.name, email=user_data.email, age=user_data.age)
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


@router.post("/users/batch", status_code=201)
async def create_users_batch(users_data: list[UserCreate], db: SessionDep):
    """
    Create：批量创建用户

    db.add_all()：批量添加多个对象（比循环 add 效率高）
    """
    users = [User(**u.model_dump()) for u in users_data]
    db.add_all(users)
    await db.flush()
    for user in users:
        await db.refresh(user)
    return {"count": len(users), "users": users}


@router.get("/users", response_model=PaginatedResponse)
async def list_users(
    db: SessionDep,
    pagination: PaginationDep,
    name: Annotated[Optional[str], Query(description="姓名模糊搜索")] = None,
    min_age: Annotated[Optional[int], Query(description="最小年龄")] = None,
    max_age: Annotated[Optional[int], Query(description="最大年龄")] = None,
):
    """
    Read：分页 + 条件查询

    SQLAlchemy 2.0 风格：
    - select(User)：等价于 SELECT * FROM users
    - .where()：添加 WHERE 条件
    - .ilike()：模糊匹配（不区分大小写）
    - .order_by()：排序
    - .offset() / .limit()：分页
    """
    stmt = select(User)
    filters = []
    if name:
        filters.append(User.name.ilike(f"%{name}%"))
    if min_age is not None:
        filters.append(User.age >= min_age)
    if max_age is not None:
        filters.append(User.age <= max_age)
    if filters:
        stmt = stmt.where(and_(*filters))

    # 统计总数（先查条件，再 count）
    total_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(total_stmt)
    total = total_result.scalar()

    # 查询分页数据
    stmt = stmt.offset(pagination.offset).limit(pagination.page_size).order_by(User.id.desc())
    result = await db.execute(stmt)
    users = result.scalars().all()

    return {
        "total": total,
        "page": pagination.page,
        "page_size": pagination.page_size,
        "items": users,
    }


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: SessionDep):
    """
    Read：按 ID 查询单个用户

    db.get(Model, id)：按主键查询，最常用的查询方式
    如果找不到，抛出 NotFoundError（本地定义的异常）
    """
    user = await db.get(User, user_id)
    if not user:
        raise NotFoundError(f"用户 ID {user_id} 不存在")
    return user


@router.get("/users/count/aggregate")
async def aggregate_users(
    db: SessionDep,
    min_age: Annotated[Optional[int], Query(description="最小年龄")] = None,
):
    """
    Read：聚合统计

    func.count()：计数
    func.avg()：平均值
    其他聚合函数还有：func.sum()、func.max()、func.min()
    """
    stmt = select(func.count(User.id).label("total"))
    if min_age is not None:
        stmt = stmt.where(User.age >= min_age)
    result = await db.execute(stmt)
    total = result.scalar()

    avg_stmt = select(func.avg(User.age).label("avg_age"))
    avg_result = await db.execute(avg_stmt)
    avg_age = avg_result.scalar()

    return {"total_users": total, "average_age": round(avg_age, 1) if avg_age else 0}


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_data: UserUpdate, db: SessionDep):
    """
    Update：部分更新（PATCH 语义）

    model_dump(exclude_unset=True)：
    - 只保留客户端实际传了的字段
    - 未传的字段保持原值（而不是 None）
    """
    user = await db.get(User, user_id)
    if not user:
        raise NotFoundError(f"用户 ID {user_id} 不存在")

    # 只更新传入的字段
    update_data = user_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)

    await db.flush()
    await db.refresh(user)
    return user


@router.delete("/users/{user_id}")
async def delete_user(user_id: int, db: SessionDep):
    """
    Delete：按 ID 删除

    db.delete()：删除单个对象
    注意：删除前最好先查询确认存在
    """
    user = await db.get(User, user_id)
    if not user:
        raise NotFoundError(f"用户 ID {user_id} 不存在")
    await db.delete(user)
    return {"message": f"用户 {user.name} 已删除"}


@router.delete("/users")
async def delete_users_by_condition(
    db: SessionDep,
    age: Annotated[int, Query(description="删除指定年龄的用户")],
):
    """
    Delete：条件删除

    delete(User).where()：语句级删除，比先查询再删除效率高
    result.rowcount：返回影响的行数
    """
    stmt = delete(User).where(User.age == age)
    result = await db.execute(stmt)
    await db.flush()
    return {"message": f"已删除 {result.rowcount} 名年龄为 {age} 的用户"}


# ============================================================
# Post CRUD
# ============================================================

@router.post("/posts", response_model=PostResponse, status_code=201)
async def create_post(post_data: PostCreate, db: SessionDep):
    """
    Create：创建文章（带外键校验）

    创建文章前先验证 author_id 对应的用户是否存在
    这就是业务校验
    """
    author = await db.get(User, post_data.author_id)
    if not author:
        raise NotFoundError(f"作者 ID {post_data.author_id} 不存在")
    post = Post(title=post_data.title, content=post_data.content, author_id=post_data.author_id)
    db.add(post)
    await db.flush()
    await db.refresh(post)
    # 手动赋值 author_name（Post 模型没有这个字段，用于响应）
    post.author_name = author.name
    return post


@router.get("/posts", response_model=list[PostResponse])
async def list_posts(
    db: SessionDep,
    author_id: Annotated[Optional[int], Query(description="按作者筛选")] = None,
):
    """
    Read：查询文章列表

    关联查询：通过 post.author 自动获取作者信息
    这得益于 models.py 中定义的 relationship
    """
    stmt = select(Post).order_by(Post.created_at.desc())
    if author_id is not None:
        stmt = stmt.where(Post.author_id == author_id)
    result = await db.execute(stmt)
    posts = result.scalars().all()
    for post in posts:
        post.author_name = post.author.name
    return posts


@router.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: int, db: SessionDep):
    """Read：按 ID 查询文章"""
    post = await db.get(Post, post_id)
    if not post:
        raise NotFoundError(f"文章 ID {post_id} 不存在")
    post.author_name = post.author.name
    return post


@router.put("/posts/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, post_data: PostUpdate, db: SessionDep):
    """Update：更新文章"""
    post = await db.get(Post, post_id)
    if not post:
        raise NotFoundError(f"文章 ID {post_id} 不存在")
    if post_data.author_id is not None:
        author = await db.get(User, post_data.author_id)
        if not author:
            raise NotFoundError(f"作者 ID {post_data.author_id} 不存在")
    update_data = post_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(post, key, value)
    await db.flush()
    await db.refresh(post)
    post.author_name = post.author.name
    return post


@router.delete("/posts/{post_id}")
async def delete_post(post_id: int, db: SessionDep):
    """Delete：删除文章"""
    post = await db.get(Post, post_id)
    if not post:
        raise NotFoundError(f"文章 ID {post_id} 不存在")
    await db.delete(post)
    return {"message": f"文章《{post.title}》已删除"}


class NotFoundError(Exception):
    """
    自定义 404 异常

    注意：这个异常没有被全局处理器捕获
    所以会返回原始的 HTTPException 格式
    如需统一格式，应该在 main.py 中注册异常处理器
    """

    def __init__(self, detail: str):
        self.detail = detail
