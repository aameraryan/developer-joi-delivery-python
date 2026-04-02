from __future__ import annotations

from dataclasses import dataclass

from .product import Product


@dataclass
class CartItem:
    product: Product
    quantity: int
    instructions: str | None = None
