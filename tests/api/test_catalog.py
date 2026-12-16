import httpx

from qg.config import get_settings


def test_get_products_returns_valid_catalog_payload() -> None:
    """Verify the catalog endpoint responds with HTTP 200 and a non-empty product list."""
    settings = get_settings()
    url = f"{settings.base_url}/api/Products"

    with httpx.Client(timeout=settings.request_timeout_seconds) as client:
        response = client.get(url)

    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    payload = response.json()
    assert isinstance(payload, dict), f"Expected JSON object, got {type(payload).__name__}"
    assert "data" in payload, "Expected 'data' key in catalog response"
    assert isinstance(payload["data"], list), "Expected 'data' to be a list"
    assert len(payload["data"]) > 0, "Expected at least one product in catalog"

    first_product = payload["data"][0]
    assert isinstance(first_product, dict), "Expected product item to be an object"
    for required_field in ("id", "name", "price"):
        assert required_field in first_product, f"Missing '{required_field}' in product payload"