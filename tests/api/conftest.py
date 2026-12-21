from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

from qg.api import JuiceShopClient
from qg.data.factory import TestDataFactory, TestUser

BASE_URL = os.getenv("SUT_BASE_URL", "http://127.0.0.1:3000")
DEMO_EMAIL = os.getenv("JUICE_SHOP_EMAIL", "admin@juice-sh.op")
DEMO_PASSWORD = os.getenv("JUICE_SHOP_PASSWORD", "admin123")


@pytest.fixture
def api_client() -> Iterator[JuiceShopClient]:
    with JuiceShopClient(BASE_URL) as client:
        yield client


@pytest.fixture
def auth_client() -> Iterator[JuiceShopClient]:
    with JuiceShopClient(BASE_URL) as client:
        client.login(DEMO_EMAIL, DEMO_PASSWORD)
        yield client


@pytest.fixture
def demo_credentials() -> tuple[str, str]:
    return DEMO_EMAIL, DEMO_PASSWORD


@pytest.fixture
def fresh_user() -> Iterator[TestUser]:
    with JuiceShopClient(BASE_URL)  as client:
        user = TestDataFactory(client).create_user()
        yield user


@pytest.fixture
def fresh_user_client(fresh_user: TestUser) -> Iterator[JuiceShopClient]:
    with JuiceShopClient(BASE_URL) as client:
        client.login(fresh_user.email, fresh_user.password)
        yield client