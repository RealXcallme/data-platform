"""统一业务异常类 —— 视图中 raise，middleware 统一捕获"""


class BusinessException(Exception):
    """通用业务异常"""
    def __init__(self, message='业务错误', code=400, errors=None):
        self.code = code
        self.message = message
        self.errors = errors or []
        super().__init__(message)


class ValidationException(BusinessException):
    """参数校验失败"""
    def __init__(self, message='参数校验失败', errors=None):
        super().__init__(message=message, code=400, errors=errors)


class NotFoundException(BusinessException):
    """资源不存在"""
    def __init__(self, message='资源不存在'):
        super().__init__(message=message, code=404)


class PermissionDeniedException(BusinessException):
    """权限不足"""
    def __init__(self, message='权限不足'):
        super().__init__(message=message, code=403)
