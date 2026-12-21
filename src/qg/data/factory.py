from __future__ import annotations

import os
import uuid
from dataclasses import dataclass

from qg.api import AuthSession, JuiceShopClient


def current_worker_id() -> str:
    worker = os.getenv("PYTEST_XDIST_WORKER", "gw0")
    return worker.removeprefix("gw")


@dataclass(frozen=True)
class TestUser:
    __test__ = False

    email: str
    password: str
    session: AuthSession


class TestDataFactory:

    def __init__(self, client: JuiceShopClient) -> None:
        self._client = client

    def create_user(self, password: str = "TestPass123!") -> TestUser:
        worker_id = current_worker_id()
        token = uuid.uuid4().hex[:8]
        email = f"qa-w{worker_id}-{token}@example.test"

        self._client.request(
            "POST",
            "/api/Users",
            expected_status=201,
            json={
                "email": email,
                "password": password,
                "passwordRepeat": password,
                "securityQuestion":{
                    "id": 1,
                    "question": "One of your favourite pet's names?",
                    "answer": "test"
                }
            }
        )
        session = self._client.login(email, password)
        assert isinstance(session, AuthSession)
        return TestUser(email=email, password=password, session=session)

