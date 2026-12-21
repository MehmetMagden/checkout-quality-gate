from __future__ import annotations

import pytest

from qg.api import APIError, AuthSession, Basket, JuiceShopClient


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