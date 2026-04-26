"""
自定义异常模块

FastAPI 基于 HTTPException 提供了一套标准的错误响应机制
自定义异常类可以让错误处理更语义化、更统一

为什么需要自定义异常？
- NotFoundException 比 HTTPException(status_code=404) 更语义化
- 可以在一个地方统一处理所有 404 错误
- 方便后续扩展（如添加错误码、错误日志）
"""

from fastapi import HTTPException, status


class NotFoundException(HTTPException):
    """
    404 资源不存在异常

    当请求的资源（用户、文章等）不存在时抛出
    继承自 HTTPException，status_code 固定为 404
    """

    def __init__(self, detail: str = "资源不存在"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class BadRequestException(HTTPException):
    """
    400 请求参数错误异常

    当请求参数不符合要求时抛出（如格式错误、缺少必需参数）
    继承自 HTTPException，status_code 固定为 400
    """

    def __init__(self, detail: str = "请求参数错误"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ConflictException(HTTPException):
    """
    409 资源冲突异常

    当操作与现有资源冲突时抛出（如重复的唯一字段）
    继承自 HTTPException，status_code 固定为 409
    """

    def __init__(self, detail: str = "资源冲突"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)
