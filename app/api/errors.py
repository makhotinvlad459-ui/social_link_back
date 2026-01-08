from typing import Any, Dict
from fastapi import HTTPException, status


class APIError(HTTPException):

    def __init__(
            self,
            status_code: int,
            detail: str,
            error_type: str = None,
            **kwargs: Any
    ):
        super().__init__(status_code=status_code, detail=detail)
        self.error_type = error_type or self.__class__.__name__
        self.extra = kwargs


class NotFoundError(APIError):

    def __init__(self, detail: str = "Resource not found", **kwargs):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            **kwargs
        )


class ForbiddenError(APIError):
    """Ошибка - доступ запрещен"""

    def __init__(self, detail: str = "Access forbidden", **kwargs):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            **kwargs
        )


class BadRequestError(APIError):
    """Ошибка - неверный запрос"""

    def __init__(self, detail: str = "Bad request", **kwargs):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            **kwargs
        )


class UnauthorizedError(APIError):
    """Ошибка - не авторизован"""

    def __init__(self, detail: str = "Unauthorized", **kwargs):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            **kwargs
        )


def error_response(error_type: str, error_message: str) -> Dict[str, Any]:

    return {
        "result": False,
        "error_type": error_type,
        "error_message": error_message,
        "status_code": 400
    }