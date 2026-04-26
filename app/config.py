"""
配置管理模块

使用 pydantic-settings 管理应用配置，支持从 .env 文件读取环境变量

为什么要用配置管理？
- 敏感信息（数据库密码、API密钥）不应硬编码在代码中
- 不同环境（开发、测试、生产）需要不同的配置
- 方便部署和运维
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    应用配置类

    继承自 BaseSettings 的类会自动从环境变量或 .env 文件中读取配置
    配置项声明为类属性，类型注解即校验器
    """

    DATABASE_URL: str = "sqlite+aiosqlite:///./app.db"
    APP_NAME: str = "FastAPI 学习项目"
    DEBUG: bool = True

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


def get_settings() -> Settings:
    """
    获取配置实例的工厂函数

    为什么要用函数封装？
    - 方便测试时可以替换配置
    - 避免全局状态，方便管理
    """
    return Settings()


settings = get_settings()
