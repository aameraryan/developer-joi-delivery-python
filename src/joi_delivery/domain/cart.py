from __future__ import annotations

from dataclasses import dataclass, field

from .outlet import Outlet
from .user import User
from .cartitem import CartItem


@dataclass
class Cart:
    cart_id: str
    outlet: Outlet | None
    items: list[CartItem] = field(default_factory=list)
    user: User | None = None

    def add_item(self, item: CartItem) -> None:
        """Add item to cart, aggregating quantity if product already exists"""
        existing_item = next(
            (i for i in self.items 
             if i.product.product_id == item.product.product_id 
             and i.customizations == item.customizations),
            None
        )
        if existing_item:
            existing_item.quantity += item.quantity
        else:
            self.items.append(item)

    def remove_item(self, product_id: str) -> bool:
        """Remove all items of a product from cart"""
        original_length = len(self.items)
        self.items = [item for item in self.items if item.product.product_id != product_id]
        return len(self.items) < original_length

    def get_total_price(self) -> float:
        """Calculate total price of cart"""
        return sum(item.get_item_total() for item in self.items)

    def get_item_count(self) -> int:
        """Get total number of items (aggregated by quantity)"""
        return sum(item.quantity for item in self.items)

    def clear(self) -> None:
        """Clear all items from cart"""
        self.items = []

    def to_json(self):
        return {
            "cart_id": self.cart_id,
            "outlet": self.outlet.to_json() if self.outlet else None,
            "items": [item.to_json() for item in self.items],
            "user": self.user.to_json() if self.user else None,
            "total_price": self.get_total_price(),
            "item_count": self.get_item_count(),
        }
