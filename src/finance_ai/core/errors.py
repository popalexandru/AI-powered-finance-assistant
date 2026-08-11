"""Application errors that are safe to expose through the API."""

from typing import Any


class AppError(Exception):
    """Expected application failure with an explicit public API contract."""

    def __init__(
        self,
        *,
        status_code: int,
        code: str,
        message: str,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details
