from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Browser, BrowserContext

BASE_URL = os.getenv("SUT_BASE_URL", "http://127.0.0.1:3000")
DEMO_EMAIL = os.getenv("JUICE_SHOP_EMAIL", "admin@juice-sh.op")
DEMO_PASSWORD = os.getenv("JUICE_SHOP_PASSWORD", "admin123")
AUTH_DIR = Path(".auth")


@pytest.fixture(scope="session")
def user_storage_state(browser: Browser, tmp_path_factory: pytest.TempPathFactory) -> Path:
    state_path = AUTH_DIR / "user_state.json"
    AUTH_DIR.mkdir(parents=True, exist_ok=True)

    context = browser.new_context(base_url=BASE_URL)
    page = context.new_page()
    page.goto("/#/login", wait_until="domcontentloaded")

    # Juice Shop modal/dismiss, if there is, can be closed here
    page.get_by_label("Login email").fill(DEMO_EMAIL)
    page.get_by_label("Login password").fill(DEMO_PASSWORD)
    page.get_by_role("button", name="Log in").click()
    page.wait_for_url("**search**", timeout=10000)

    context.storage_state(path=str(state_path))
    context.close()
    return state_path


@pytest.fixture
def authenticated_context(
    browser: Browser,
    user_storage_state: Path
) -> Iterator[BrowserContext]:
    context = browser.new_context(
        base_url=BASE_URL,
        storage_state=str(user_storage_state),
    )
    yield context
    context.close()
