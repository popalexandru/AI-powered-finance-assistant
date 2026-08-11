import os

import httpx
import pytest

os.environ["DATABASE_URL"] = "postgresql+psycopg://test:test@localhost:5432/test"

from finance_ai.main import app


@pytest.mark.anyio
async def test_health_check_returns_service_status() -> None:
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "finance-ai-platform"}
    assert response.headers["X-Request-ID"]
