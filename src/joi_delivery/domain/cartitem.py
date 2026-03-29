"""CartItem model for representing products in cart/order with quantity and customizations"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .product import Product
    from .customization import Customization


@dataclass
class CartItem:
    """Represents a product in cart/order with quantity and customizations"""
    product: Product
    quantity: int
    customizations: list[Customization] = field(default_factory=list)

    def get_item_total(self) -> float:
        """Calculate total for this cart item including customization costs"""
        base_price = self.product.mrp * self.quantity
        customization_cost = sum(c.additional_cost for c in self.customizations)
        return base_price + customization_cost

    def to_json(self):
        return {
            "product": self.product.to_json(),
            "quantity": self.quantity,
            "customizations": [c.to_json() for c in self.customizations],
            "item_total": self.get_item_total(),
        }
