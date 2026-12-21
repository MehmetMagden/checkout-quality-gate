from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


# change api data to useable object
@dataclass(frozen=True)
class Product:
    id: int
    name: str
    description: str
    price: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Product:
        return cls(
            id=int(data["id"]),
            name=str(data["name"]),
            description=str(data.get("description", "")),
            price=float(data["price"]),
        )


# change api data to useable object
@dataclass(frozen=True)
class AuthSession:
    token: str
    bid: int | None
    email: str

    @classmethod
    def from_login_response(cls, data: Mapping[str, Any]) -> AuthSession:
        auth = data["authentication"]
        return cls(
            token=str(auth["token"]),
            bid=int(auth["bid"]) if auth.get("bid") is not None else None,
            email=str(auth.get("umail", ""))
        )


@dataclass(frozen=True)
class BasketItem:
    id: int
    product_id: int
    name: str
    quantity: int
    price: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> BasketItem:
        product = data.get("Product")
        product_map = product if isinstance(product, Mapping) else {}
        return cls(
            id=int(data["id"]),
            product_id=int(data.get("ProductId", product_map.get("id", 0))),
            name=str(product_map.get("name", "")),
            quantity=int(data.get("quantity", 0)),
            price=float(product_map.get("price", 0.0)),
        )


@dataclass(frozen=True)
class Basket:
    id: int
    items: tuple[BasketItem, ...]

    @classmethod
    def from_basket_response(cls, data: Mapping[str, Any]) -> Basket:
        raw_data = data.get("data")
        basket_map = raw_data if isinstance(raw_data, Mapping) else data
        raw_products = basket_map.get("Products")
        items: list[BasketItem] = []
        if isinstance(raw_products, list):
            for entry in raw_products:
                if isinstance(entry, Mapping):
                    line_item = entry.get("BasketItem")
                    if isinstance(line_item, Mapping):
                        merged: dict[str, Any] = dict(line_item)
                        merged.setdefault("Product", entry)
                        items.append(BasketItem.from_dict(merged))
                    else:
                        items.append(BasketItem.from_dict(entry))
        return cls(
            id=int(basket_map.get("id", 0)),
            items=tuple(items),
        )
