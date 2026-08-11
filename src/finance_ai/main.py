"""FastAPI application entry point."""

import logging
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.middleware.base import RequestResponseEndpoint

from finance_ai.core.config import get_settings
from finance_ai.core.errors import AppError
from finance_ai.core.logging import configure_logging

logger = logging.getLogger(__name__)


def _error_body(
    *,
    request: Request,
    code: str,
    message: str,
    details: list[dict[str, object]] | None = None,
) -> dict[str, object]:
    error: dict[str, object] = {
        "code": code,
        "message": message,
        "request_id": getattr(request.state, "request_id", None),
    }
    if details:
        error["details"] = details
    return {"error": error}


async def app_error_handler(request: Request, error: AppError) -> JSONResponse:
    """Return expected failures in the public error format."""

    return JSONResponse(
        status_code=error.status_code,
        content=_error_body(
            request=request,
            code=error.code,
            message=error.message,
            details=error.details,
        ),
    )


async def validation_error_handler(request: Request, error: RequestValidationError) -> JSONResponse:
    """Expose validation locations and messages, never the submitted values."""

    details = [
        {"location": list(item["loc"]), "message": item["msg"]} for item in error.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=_error_body(
            request=request,
            code="validation_error",
            message="Request validation failed",
            details=details,
        ),
    )


def create_app() -> FastAPI:
    """Build the web application with its process-level dependencies."""

    settings = get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title="Finance AI Platform")
    app.state.settings = settings
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)

    @app.middleware("http")
    async def log_request(request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        request.state.request_id = request_id
        started_at = perf_counter()
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round((perf_counter() - started_at) * 1_000),
            },
        )
        return response

    @app.get("/health", tags=["operations"])
    async def health_check() -> dict[str, str]:
        """Report whether the API process is able to serve requests."""

        return {"status": "ok", "service": "finance-ai-platform"}

    return app


app = create_app()
