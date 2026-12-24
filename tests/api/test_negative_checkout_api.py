from __future__ import annotations

import pytest

from qg.api import APIError, JuiceShopClient
from qg.data.factory import TestUser


@pytest.mark.risk("R-02")
def test_add_nonexistent_product_rejected_r02(
        fresh_user: TestUser,
        fresh_user_client: JuiceShopClient,
) -> None:
    """Reject adding a nonexistent product id to an isolated basket."""
    assert fresh_user.session.bid is not None

    with pytest.raises(APIError) as exc_info:
        fresh_user_client.add_to_basket(
            fresh_user.session.bid,
            product_id=999_999,
            quantity=1,
            expected_status=200,
        )

    assert exc_info.value.status_code in (400, 404, 500)


@pytest.mark.risk("R-08")
@pytest.mark.xfail(
    strict=True,
    reason="SUT defect (R-08): Juice Shop accepts duplicate checkout and" \
    " issues a new order Confirmation",
)
def test_double_checkout_submission_does_not_duplicate_order_r08(
        fresh_user: TestUser,
        fresh_user_client: JuiceShopClient,
) -> None:
    """Verify repeating checkout on an already-checked-out basket does not succeed twice"""
    assert fresh_user.session.bid is not None
    basket_id = fresh_user.session.bid

    products = fresh_user_client.search_products("Apple")
    assert products, "Expected at least one product for checout idempotency test"

    add_resp = fresh_user_client.add_to_basket(basket_id, products[0].id, quantity=1)
    payload = add_resp.json()
    raw_data = payload.get("data") if isinstance(payload, dict) else None
    assert isinstance(raw_data, dict) and raw_data.get("id") is not None

    address_resp = fresh_user_client.create_address()
    card_resp = fresh_user_client.create_card()
    address_id = int(address_resp.json()["data"]["id"])
    card_id = int(card_resp.json()["data"]["id"])

    first_checkout = fresh_user_client.checkout_basket(
        basket_id,
        address_id=address_id,
        payment_id=card_id,
        expected_status=200,
    )
    assert first_checkout.status_code == 200

    with pytest.raises(APIError) as exc_info:
        fresh_user_client.checkout_basket(
            basket_id,
            address_id=address_id,
            payment_id=card_id,
            expected_status=200,
        )

    assert exc_info.value.status_code in (400, 404, 409, 500)