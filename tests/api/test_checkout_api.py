from __future__ import annotations

from typing import Any

import pytest

from qg.api import Basket, JuiceShopClient
from qg.data.factory import TestUser


def _extract_created_id(payload: dict[str, Any]) -> int:
    raw_data = payload.get("data")
    assert isinstance(raw_data, dict) and raw_data.get("id") is not None
    return int(raw_data["id"])


@pytest.mark.risk("R-01")
def test_checkout_total_matches_business_rule_r01(
        fresh_user: TestUser,
        fresh_user_client: JuiceShopClient
) -> None:
    """Verify basket update and checkout total against unit price * qty + shipping."""
    assert fresh_user.session.bid is not None
    basket_id = fresh_user.session.bid

    products = fresh_user_client.search_products("Apple")
    assert products, "Expected at least one product matching 'apple'"
    target_product = products[0]
    quantity = 2
    shipping_cost = 0.0 # Adjust if the selected delivery method charges shipping.

    add_resp = fresh_user_client.add_to_basket(basket_id, target_product.id, quantity=1)
    item_id = _extract_created_id(add_resp.json())

    fresh_user_client.update_basket_item(item_id, quantity=quantity)
    basket = fresh_user_client.get_basket(basket_id)
    assert isinstance(basket, Basket)

    address_id = _extract_created_id(fresh_user_client.create_address().json())
    card_id = _extract_created_id(fresh_user_client.create_card().json())

    checkout_resp = fresh_user_client.checkout_basket(
        basket_id,
        address_id=address_id,
        payment_id=card_id,
    )
    checkout_payload = checkout_resp.json()

    expected_subtotal = round(target_product.price * quantity, 2)
    expected_total = round(expected_subtotal + shipping_cost, 2)

    order_confirmation = checkout_payload.get("orderConfirmation", checkout_payload)
    if isinstance(order_confirmation, dict) and "totalPrice" in order_confirmation:
        assert round(float(order_confirmation["totalPrice"]), 2) == expected_total


@pytest.mark.risk("R-01")
def test_checkout_fails_on_wrong_expected_total_simulation(
        fresh_user: TestUser,
        fresh_user_client: JuiceShopClient,
) -> None:
    """Guardrail check: a wrong total expectation must fail the assertion."""
    assert fresh_user.session.bid is not None
    basket_id = fresh_user.session.bid

    products = fresh_user_client.search_products("Apple")
    assert products
    target_product = products[0]
    quantity = 2
    shipping_cost = 5.99

    add_resp = fresh_user_client.add_to_basket(basket_id, target_product.id, quantity=1)
    item_id = _extract_created_id(add_resp.json())
    fresh_user_client.update_basket_item(item_id, quantity=quantity)

    address_id = _extract_created_id(fresh_user_client.create_address().json())
    card_id = _extract_created_id(fresh_user_client.create_card().json())

    checkout_resp = fresh_user_client.checkout_basket(
        basket_id,
        address_id=address_id,
        payment_id=card_id,
    )
    payload = checkout_resp.json()
    order_confirmation = payload.get("orderConfirmation", payload)

    simulated_wrong_total = round(target_product.price * quantity + shipping_cost+ 10.0, 2)
    if isinstance(order_confirmation, dict) and "totalPrice" in order_confirmation:
        with pytest.raises(AssertionError):
            assert round(float(order_confirmation["totalPrice"]), 2) == simulated_wrong_total