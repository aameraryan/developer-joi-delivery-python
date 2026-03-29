from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User
    from .product import Product


@dataclass
class Review:
    """Review/Rating for a product or delivery"""
    review_id: str
    user: User
    product: Product
    rating: int  # 1-5 stars
    comment: str
    created_at: datetime = field(default_factory=datetime.now)
    is_verified_purchase: bool = False

    def __post_init__(self):
        """Validate rating is between 1-5"""
        if not (1 <= self.rating <= 5):
            raise ValueError(f"Rating must be between 1-5, got {self.rating}")

    def to_json(self):
        return {
            "review_id": self.review_id,
            "user": {
                "user_id": self.user.user_id,
                "username": self.user.username or self.user.first_name,
            },
            "product": {
                "product_id": self.product.product_id,
                "product_name": self.product.product_name,
            },
            "rating": self.rating,
            "comment": self.comment,
            "created_at": self.created_at.isoformat(),
            "is_verified_purchase": self.is_verified_purchase,
        }
