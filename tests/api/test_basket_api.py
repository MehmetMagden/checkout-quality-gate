from __future__ import annotations

import pytest

from qg.api import APIError, AuthSession, Basket, JuiceShopClient
from qg.data.factory import TestUser


def test_get_basket_without_auth_returns_401(api_client: JuiceShopClient) -> None:
    with pytest.raises(APIError) as exc_info:
        api_client.get_basket(1, expected_status=200)
    assert exc_info.value.status_code in (401, 403)


def test_add_and_read_basket_item_with_cleanup(
        auth_client: JuiceShopClient,
        demo_credentials: tuple[str, str],
) -> None:
    email, password = demo_credentials
    session = auth_client.login(email, password)
    assert isinstance(session, AuthSession)
    assert session.bid is not None

    products = auth_client.search_products("Apple")
    assert products, "There must be at least a product to test"
    product_id = products[0].id

    # Seed/ clear the save from previous runs
    existing = auth_client.get_basket(session.bid)
    assert isinstance(existing, Basket)
    for item in existing.items:
        if item.product_id == product_id:
            auth_client.remove_basket_item(item.id) 

    add_resp = auth_client.add_to_basket(session.bid, product_id, quantity=1)
    created_id: int | None = None
    try:
        payload = add_resp.json()
        raw_data = payload.get("data") if isinstance(payload, dict) else None
        if isinstance(raw_data, dict) and raw_data.get("id") is not None:
            created_id = int(raw_data["id"])

        basket = auth_client.get_basket(session.bid)
        assert isinstance(basket, Basket)
        assert any(item.product_id == product_id for item in basket.items)
    finally:
        if created_id is not None:
            auth_client.remove_basket_item(created_id)


def test_add_invalid_product_to_basket_raises_api_error(
        auth_client: JuiceShopClient,
        demo_credentials: tuple[str, str],
) -> None:
    email, password = demo_credentials
    session = auth_client.login(email, password)
    assert isinstance(session, AuthSession)
    assert session.bid is not None

    with pytest.raises(APIError) as exc_info:
        auth_client.add_to_basket(session.bid, product_id=999999, quantity=1, expected_status=200)
    assert exc_info.value.status_code in (400, 404, 500)


@pytest.mark.risk("R-03")
def test_isolated_user_basket_crud(
        fresh_user: TestUser,
        fresh_user_client: JuiceShopClient,
) -> None:
    assert fresh_user.session.bid is not None
    products = fresh_user_client.search_products("Apple")
    assert products, "There must be at least a product to test"
    product_id = products[0].id

    add_resp = fresh_user_client.add_to_basket(fresh_user.session.bid, product_id, quantity=1)
    payload = add_resp.json()
    raw_data = payload.get("data") if isinstance(payload, dict) else None
    assert isinstance(raw_data, dict) and raw_data.get("id") is not None
    created_id = int(raw_data["id"])

    try:
        fresh_user_client.update_basket_item(created_id, quantity=3)
        basket = fresh_user_client.get_basket(fresh_user.session.bid)
        assert isinstance(basket, Basket)
        item = next((i for i in basket.items if i.id == created_id), None)
        assert item is not None
        assert item.quantity == 3
    finally:
        fresh_user_client.remove_basket_item(created_id)