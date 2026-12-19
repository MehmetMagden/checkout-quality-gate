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