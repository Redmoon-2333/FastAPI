# FastAPI 学习路径

> 从零开始，循序渐进学习 FastAPI

---

## 学习路径总览

```
L1 入门    →  L2 请求与响应  →  L3 核心概念  →  L4 数据库实战  →  L5 高级特性
(最简单)                        (依赖注入)        (ORM CRUD)       (异常/响应)
```

| 阶段 | 文档 | 核心知识点 | 对应官方教程 |
|------|------|-----------|-------------|
| **L1 入门** | [L1_入门.md](./L1_入门.md) | 4步创建API、路径参数、装饰器 | First Steps, Path Params |
| **L2 请求与响应** | [L2_请求与响应.md](./L2_请求与响应.md) | 查询参数、请求体、枚举、类型校验 | Query Params, Request Body |
| **L3 核心概念** | [L3_核心概念.md](./L3_核心概念.md) | 依赖注入、中间件 | Dependencies, Middleware |
| **L4 数据库实战** | [L4_数据库实战.md](./L4_数据库实战.md) | SQLAlchemy ORM CRUD、分页聚合 | SQLAlchemy |
| **L5 高级特性** | [L5_高级特性.md](./L5_高级特性.md) | 响应类型、异常处理、统一格式 | Response Model, Handling Errors |

---

## 快速开始

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

访问 `http://127.0.0.1:8000/docs` 查看 Swagger UI

---

## 项目结构

```
FastAPI/
├── main.py                 # 应用入口
├── app/
│   ├── config.py           # 配置管理
│   ├── database.py         # 数据库连接
│   ├── models.py           # SQLAlchemy 模型
│   ├── schemas.py          # Pydantic 模型
│   ├── dependencies.py     # 依赖注入
│   ├── exceptions.py       # 自定义异常
│   └── routers/
│       ├── basics.py       # L1 入门
│       ├── requests.py     # L2 请求与响应
│       ├── dependency_injection.py  # L3 依赖注入
│       ├── middleware_demo.py       # L3 中间件
│       ├── crud.py         # L4 数据库 CRUD
│       └── responses.py    # L5 响应与异常
└── docs/                   # 学习文档
```

---

## 学习建议

1. **按顺序学习**：每个阶段建立在前一个阶段之上
2. **动手实践**：每个端点都在 `/docs` 中尝试调用
3. **理解原理**：先看文档，再看代码，结合理解
4. **举一反三**：尝试修改代码，观察不同行为
