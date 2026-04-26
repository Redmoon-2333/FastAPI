"""
Pydantic 模型定义模块

用于请求数据校验（Request）和响应数据序列化（Response）

为什么需要 Pydantic？
- 自动校验请求数据，不合法直接返回错误
- 自动序列化响应数据为 JSON
- 类型提示让 IDE 支持更好，代码更健壮

三种 Schema 分离原则：
- Create 模型：创建时必须的字段
- Update 模型：更新时可选的字段（都用 Optional）
- Response 模型：从 ORM 对象转换而来
"""

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    """
    创建用户的请求模型

    Field(...) 中的 ... 表示该字段必填
    Field(None) 表示可选
    """
    name: str = Field(..., min_length=1, max_length=50)
    # min_length=1：最少 1 个字符
    # max_length=50：最多 50 个字符

    email: EmailStr
    # EmailStr：自动校验邮箱格式，需要安装 email-validator

    age: int = Field(default=0, ge=0, le=200)
    # ge=0：大于等于 0
    # le=200：小于等于 200


class UserUpdate(BaseModel):
    """
    更新用户的请求模型

    所有字段都是 Optional，因为更新时不需要传所有字段
    """
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=0, le=200)


class UserResponse(BaseModel):
    """
    用户响应模型

    model_config = {"from_attributes": True} 允许从 ORM 对象构建模型
    （替代旧版本的 orm_mode = True）
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    age: int
    created_at: datetime
    updated_at: datetime


class PostCreate(BaseModel):
    """创建文章的请求模型"""
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1, max_length=2000)
    author_id: int  # 创建文章时必须指定作者


class PostUpdate(BaseModel):
    """更新文章的请求模型"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    author_id: Optional[int] = None  # 可以转移文章作者


class PostResponse(BaseModel):
    """文章响应模型"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    author_id: int
    author_name: str = ""  # 非数据库字段，手动赋值
    created_at: datetime
    updated_at: datetime


class PaginatedResponse(BaseModel):
    """
    分页响应模型

    统一分页返回格式，包含总数、当前页、每页数量、数据列表
    """
    total: int  # 总记录数
    page: int  # 当前页码
    page_size: int  # 每页数量
    items: list  # 当前页的数据列表
