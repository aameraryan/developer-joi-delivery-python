from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import TYPE_CHECKING

from .cartitem import CartItem

if TYPE_CHECKING:
    from .user import User
    from .outlet import Outlet


class OrderStatus(str, Enum):
    """Order status lifecycle"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentStatus(str, Enum):
    """Payment status for an order"""
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"


@dataclass
class Order:
    """Order aggregate - represents a customer's order"""
    order_id: str
    user: User
    outlet: Outlet
    items: list[CartItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    estimated_delivery: datetime | None = None
    status_history: list[tuple[OrderStatus, datetime]] = field(default_factory=list)
    total_price: float = 0.0
    delivery_address: str | None = None
    special_instructions: str | None = None

    def __post_init__(self):
        """Initialize status history with current status"""
        if not self.status_history:
            self.status_history.append((self.status, self.created_at))
        self._calculate_total()

    def _calculate_total(self) -> None:
        """Recalculate total price from items"""
        self.total_price = sum(item.get_item_total() for item in self.items)

    def add_item(self, item: CartItem) -> None:
        """Add item to order"""
        self.items.append(item)
        self._calculate_total()

    def remove_item(self, product_id: str) -> bool:
        """Remove item from order by product_id; returns True if found and removed"""
        original_length = len(self.items)
        self.items = [item for item in self.items if item.product.product_id != product_id]
        if len(self.items) < original_length:
            self._calculate_total()
            return True
        return False

    def update_status(self, new_status: OrderStatus) -> None:
        """Update order status and record in history"""
        if new_status != self.status:
            self.status = new_status
            self.status_history.append((new_status, datetime.now()))

    def can_be_cancelled(self) -> bool:
        """Check if order can still be cancelled"""
        return self.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]

    def to_json(self):
        return {
            "order_id": self.order_id,
            "user": self.user.to_json() if self.user else None,
            "outlet": self.outlet.to_json() if self.outlet else None,
            "items": [item.to_json() for item in self.items],
            "status": self.status.value,
            "payment_status": self.payment_status.value,
            "created_at": self.created_at.isoformat(),
            "estimated_delivery": self.estimated_delivery.isoformat() if self.estimated_delivery else None,
            "status_history": [
                {"status": status.value, "timestamp": timestamp.isoformat()}
                for status, timestamp in self.status_history
            ],
            "total_price": self.total_price,
            "delivery_address": self.delivery_address,
            "special_instructions": self.special_instructions,
        }
