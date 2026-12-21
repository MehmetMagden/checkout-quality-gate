from __future__ import annotations

from collections.abc import Mapping

import httpx

from qg.api.models import AuthSession, Basket, Product


class APIError(AssertionError):
    """Throw when can not receive expected API status code"""

    def __init__(self, method: str, path: str, status_code: int, detail: str) -> None:
        self.method = method
        self.path = path
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"{method} {path} -> HTTP {status_code}: {detail}")


class JuiceShopClient:
    def __init__(self, base_url: str, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(base_url=self.base_url, timeout=timeout)
        self._token: str | None = None

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> JuiceShopClient:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _headers(self) -> dict[str, str]:
        if not self._token:
            return {}
        return {"Authorization": f"Bearer {self._token}"}

    def request(
        self,
        method: str,
        path: str,
        *,
        expected_status: int | None = None,
        **kwargs: object,
    ) -> httpx.Response:
        raw_headers = kwargs.pop("headers", None)
        extra_headers = dict(raw_headers) if isinstance(raw_headers, Mapping) else {}
        headers = {**self._headers(), **extra_headers}
        response = self._client.request(method, path, headers=headers, **kwargs) # type: ignore[arg-type]

        if expected_status is not None and response.status_code != expected_status:
            detail = response.text[:300].strip() or "empty answer"
            raise APIError(
                method=method,
                path=path,
                status_code=response.status_code,
                detail=f"expected {expected_status}, received {response.status_code} | {detail}",
            )
        return response

    def login(
            self, email: str, password: str, *, expected_status: int = 200
    ) -> AuthSession | httpx.Response:
        response = self.request(
            "POST",
            "/rest/user/login",
            json={"email": email, "password": password},
            expected_status=expected_status,
        )
        if expected_status == 200:
            session = AuthSession.from_login_response(response.json())
            self._token = session.token
            return session
        return response

    def search_products(self, query: str = "") -> list[Product]:
        response = self.request(
            "GET",
            "/rest/products/search",
            params={"q": query},
            expected_status=200
        )
        items = response.json().get("data", [])
        return [Product.from_dict(item) for item in items]

    def get_basket(self, basket_id: int, *, expected_status: int = 200) -> Basket | httpx.Response:
        response = self.request(
            "GET",
            f"/rest/basket/{basket_id}",
            expected_status=expected_status
        )
        if expected_status == 200:
            return Basket.from_basket_response(response.json())
        return response

    def add_to_basket(
            self,
            basket_id: int,
            product_id: int,
            quantity: int = 1,
            *,
            expected_status: int = 200,
    ) -> httpx.Response:
        return self.request(
            "POST",
            "/api/BasketItems",
            json={
                "BasketId": basket_id,
                "ProductId": product_id,
                "quantity": quantity,
            },
            expected_status=expected_status,
        )

    def remove_basket_item(self, item_id: int, *, expected_status: int = 200) -> httpx.Response:
        return self.request(
            "DELETE",
            f"/api/BasketItems/{item_id}",
            expected_status=expected_status,
        )

    def update_basket_item(
        self,
        item_id: int,
        quantity: int,
        *,
        expected_status: int = 200
    ) -> httpx.Response:
        return self.request(
            "PUT","" \
            f"/api/BasketItems/{item_id}",
            json={"quantity": quantity},
            expected_status=expected_status,
        )

        
