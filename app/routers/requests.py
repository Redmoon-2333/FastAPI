"""
L2 请求与响应：参数与数据

本模块演示：
1. 查询参数（URL ?key=value）
2. 路径参数（URL /{id}）
3. 请求体（POST JSON 数据）
4. Pydantic 模型校验
"""

from fastapi import APIRouter, Query, Path
from pydantic import BaseModel, Field
from typing import Annotated
from enum import Enum

# APIRouter(prefix, tags)：路由容器，统一管理一组相关端点
# prefix：所有路由的前缀，如 /requests
# tags：Swagger UI 中的分类标签
router = APIRouter(prefix="/requests", tags=["L2 请求与响应"])


# --- 预定义枚举：限制路径参数只能是特定值 ---
class ModelName(str, Enum):
    """
    枚举类：继承 str 和 Enum

    为什么继承 str？
    - 方便 JSON 序列化时直接返回字符串值
    - Swagger UI 能识别为 string 类型
    """
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


# --- 模拟数据库（用于演示，生产环境用真实数据库）---
FAKE_ITEMS_DB = [
    {"item_name": "Foo"},
    {"item_name": "Bar"},
    {"item_name": "Baz"},
]

fake_items_db = [
    {"item_name": "Foo", "description": "The Foo item", "price": 50.2},
    {"item_name": "Bar", "description": "The Bar item", "price": 60.3},
    {"item_name": "Baz", "description": "The Baz item", "price": 70.4},
]

fake_users = [
    {"user_id": 1, "name": "Alice", "age": 20},
    {"user_id": 2, "name": "Bob", "age": 21},
    {"user_id": 3, "name": "Charlie", "age": 22},
]


# ============================================================
# 路径参数
# ============================================================

@router.get("/items/{item_id}")
async def read_item(item_id: int):
    """
    路径参数：URL 中的 {item_id} 自动注入为函数参数

    FastAPI 会自动：
    1. 从 URL 提取 item_id 的值
    2. 尝试转换为 int 类型（这里声明了类型）
    3. 校验是否为整数（不是则返回 422 错误）
    4. 注入到函数参数中
    """
    return {"item_id": item_id}


@router.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    """
    枚举路径参数：限制只能是预定义的值

    Swagger UI 会显示下拉框，只允许选择预定义值
    model_name 是 ModelName 枚举类型，比较时用 is 或 .value
    """
    if model_name is ModelName.alexnet:
        return {"model_name": model_name, "message": "Deep Learning FTW!"}
    if model_name.value == "lenet":
        return {"model_name": model_name, "message": "LeCNN all the images"}
    return {"model_name": model_name, "message": "Have some residuals"}


# ============================================================
# 查询参数
# ============================================================

@router.get("/items/")
async def read_items(
    skip: int = Query(default=0, ge=0, description="跳过的数量"),
    limit: int = Query(default=10, ge=1, le=100, description="返回的数量"),
):
    """
    查询参数：URL ?skip=0&limit=10

    Query()：声明这是一个查询参数（非路径参数）
    - default：默认值，不传时使用
    - ge=0：greater than or equal，大于等于 0
    - le=100：less than or equal，小于等于 100
    - description：参数描述，Swagger UI 会显示
    """
    return fake_items_db[skip : skip + limit]


@router.get("/items/optional")
async def read_item_optional(
    item_id: str,
    q: str | None = Query(default=None, description="可选的查询参数"),
):
    """
    可选查询参数：默认值 None

    - str | None：类型是字符串或 None
    - default=None：可以不传，不传时为 None
    """
    item = {"item_id": item_id}
    if q:
        item["q"] = q
    return item


@router.get("/items/bool")
async def read_item_bool(
    item_id: str,
    q: str | None = None,
    short: bool = Query(default=False, description="是否简短模式"),
):
    """
    布尔类型转换：自动解析多种字符串格式

    FastAPI 能把以下值都转为 bool：
    - 1 / 0
    - true / false（不区分大小写）
    - yes / no
    - on / off
    """
    item = {"item_id": item_id}
    if q:
        item["q"] = q
    if not short:
        item["description"] = "This is an amazing item with a long description"
    return item


# ============================================================
# 路径参数 + 查询参数组合
# ============================================================

@router.get("/users/{user_id}/items/{item_id}")
async def read_user_item(
    user_id: int,
    item_id: str,
    q: str | None = Query(default=None),
    short: bool = Query(default=False),
):
    """
    组合：路径参数 + 查询参数

    FastAPI 自动区分：
    - 路径参数：{user_id}, {item_id}，来自 URL 路径
    - 查询参数：?q=xxx&short=xxx，来自 URL ? 后面的部分
    """
    item = {"item_id": item_id, "owner_id": user_id}
    if q:
        item["q"] = q
    if not short:
        item["description"] = "This is an amazing item"
    return item


# ============================================================
# 请求体
# ============================================================

class ItemCreate(BaseModel):
    """
    创建物品的请求体模型

    Field()：定义字段的校验规则和元数据
    - ...（省略号）：必填字段
    - default=None：可选字段
    - min_length / max_length：字符串长度限制
    - gt / ge / lt / le：数值大小限制
    - description：字段描述，Swagger UI 显示
    """
    name: str = Field(..., min_length=1, max_length=50, description="物品名称")
    description: str | None = Field(default=None, max_length=200, description="物品描述")
    price: float = Field(..., gt=0, description="物品价格必须大于0")
    quantity: int = Field(default=0, ge=0, description="物品数量必须大于等于0")


class ItemResponse(BaseModel):
    """物品响应体模型"""
    name: str
    description: str | None = None
    price: float
    quantity: int


@router.post("/items/", status_code=201)
async def create_item(item: ItemCreate):
    """
    请求体端点

    - status_code=201：创建成功返回 201（而非默认的 200）
    - item: ItemCreate：请求体会自动校验，不符合则返回 422
    """
    return {
        "message": "创建成功",
        "item": item,
    }


@router.put("/items/{item_id}")
async def update_item(item_id: int, item: ItemCreate):
    """
    PUT 端点：路径参数 + 请求体

    - item_id：路径参数，来自 URL
    - item：请求体，来自 JSON
    """
    return {
        "item_id": item_id,
        "item": item,
    }


# --- 嵌套 Pydantic 模型示例 ---
class UserBase(BaseModel):
    """用户基础模型"""
    name: str
    email: str
    age: int = 0


class UserCreate(UserBase):
    """
    创建用户模型：继承自 UserBase

    class UserCreate(UserBase) 会继承 UserBase 的所有字段
    如果不加任何字段，等同于 UserBase
    """
    pass


class UserResponse(UserBase):
    """用户响应模型：继承 + 添加 id 字段"""
    id: int


@router.post("/users/", status_code=201)
async def create_user(user: UserCreate):
    """
    嵌套模型示例：创建用户时自动生成 id
    """
    new_user = {"id": len(fake_users) + 1, **user.model_dump()}
    return new_user
