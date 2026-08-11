import os

import httpx
import pytest
from fastapi import FastAPI

os.environ["DATABASE_URL"] = "postgresql+psycopg://test:test@localhost:5432/test"

from finance_ai.core.errors import AppError
from finance_ai.main import app_error_handler


@pytest.mark.anyio
async def test_app_error_has_a_stable_public_contract() -> None:
    app = FastAPI()
    app.add_exception_handler(AppError, app_error_handler)

    @app.get("/example")
    async def example() -> None:
        raise AppError(status_code=409, code="duplicate_transaction", message="Transaction exists")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/example")

    assert response.status_code == 409
    assert response.json() == {
        "error": {
            "code": "duplicate_transaction",
            "message": "Transaction exists",
            "request_id": None,
        }
    }
