from __future__ import annotations

import os

import pytest

from qg.api import APIError, AuthSession, JuiceShopClient, Product

BASE_URL = os.getenv("SUT_BASE_URL", "http://127.0.0.1:3000")
DEMO_EMAIL = os.getenv("JUICE_SHOP_EMAIL", "admin@juice-sh.op")
DEMO_PASSWORD = os.getenv("JUICE_SHOP_PASSWORD", "admin123")


def test_login_success_returns_auth_session() -> None:
    with JuiceShopClient(BASE_URL) as client:
        session = client.login(DEMO_EMAIL, DEMO_PASSWORD)
        assert isinstance(session, AuthSession)
        assert session.token

def test_login_invalid_password_raises_api_error() -> None:
    with JuiceShopClient(BASE_URL) as client:
        with pytest.raises(APIError) as exc_info:
            client.login(DEMO_EMAIL, "wrong-password-check", expected_status=200)
        assert exc_info.value.status_code in (400, 401, 500)

def test_search_products_returns_typed_models() -> None:
    with JuiceShopClient(BASE_URL) as client:
        products = client.search_products("Apple")
        assert isinstance(products, list)
        assert all(isinstance(item, Product) for item in products)

