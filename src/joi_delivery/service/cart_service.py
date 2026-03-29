from typing import Optional

from ..controller.models import AddProductRequest, CartProductInfo, CustomizationRequest
from ..domain.cart import Cart
from ..domain.customization import Customization
from ..domain.cartitem import CartItem
from ..domain.user import User
from ..exceptions import (
    UserNotFound,
    ProductNotFound,
    CartNotFound,
    InvalidQuantity,
)
from ..service.product_service import ProductService
from ..service.user_service import UserService


class CartService:
    def __init__(self, user_service: UserService, product_service: ProductService, cart_for_users: dict):
        self.user_service = user_service
        self.product_service = product_service
        self.user_carts = cart_for_users

    def add_product_to_cart_for_user(self, add_product_request: AddProductRequest) -> CartProductInfo:
        """Add product to user's cart with quantity and customizations"""
        # Validate quantity
        if add_product_request.quantity < 1:
            raise InvalidQuantity(add_product_request.quantity)

        # Fetch user (will raise UserNotFound if not exists)
        user = self._get_user_or_raise(add_product_request.user_id)

        # Fetch cart (will raise CartNotFound if not exists)
        cart = self._get_cart_or_raise(add_product_request.user_id)

        # Fetch product (will raise ProductNotFound if not exists)
        product = self._get_product_or_raise(
            add_product_request.product_id,
            add_product_request.outlet_id
        )

        # Convert customization requests to domain objects
        customizations: list[Customization] = [
            Customization(
                option_name=c.option_name,
                option_value=c.option_value,
                additional_cost=c.additional_cost,
            )
            for c in add_product_request.customizations
        ]

        # Create cart item with quantity and customizations
        cart_item = CartItem(
            product=product,
            quantity=add_product_request.quantity,
            customizations=customizations,
        )

        # Add item to cart (handles aggregation of duplicate products)
        cart.add_item(cart_item)

        result = CartProductInfo(
            cart=cart.to_json(),
            product=product.to_json(),
            selling_price=getattr(product, 'selling_price', None)
        )
        return result

    def get_cart_for_user(self, user_id: str) -> Optional[Cart]:
        """Get cart for a user; raises exception if not found"""
        return self._get_cart_or_raise(user_id)

    def fetch_cart_for_user(self, user: User) -> Optional[Cart]:
        """Fetch cart for a user object"""
        if user is None:
            raise UserNotFound("")
        return self.user_carts.get(user.user_id)

    def clear_cart_for_user(self, user_id: str) -> None:
        """Clear all items from a user's cart"""
        user = self._get_user_or_raise(user_id)
        cart = self._get_cart_or_raise(user_id)
        cart.clear()

    def remove_product_from_cart(self, user_id: str, product_id: str) -> None:
        """Remove a product from user's cart"""
        user = self._get_user_or_raise(user_id)
        cart = self._get_cart_or_raise(user_id)
        if not cart.remove_item(product_id):
            raise ProductNotFound(product_id, cart.outlet.outlet_id if cart.outlet else "unknown")

    def get_cart_total(self, user_id: str) -> float:
        """Get total price of user's cart"""
        cart = self._get_cart_or_raise(user_id)
        return cart.get_total_price()

    # Private helper methods

    def _get_user_or_raise(self, user_id: str) -> User:
        """Get user by ID or raise UserNotFound exception"""
        user = self.user_service.fetch_user_by_id(user_id)
        if user is None:
            raise UserNotFound(user_id)
        return user

    def _get_cart_or_raise(self, user_id: str) -> Cart:
        """Get cart for user or raise CartNotFound exception"""
        cart = self.user_carts.get(user_id)
        if cart is None:
            raise CartNotFound(user_id)
        return cart

    def _get_product_or_raise(self, product_id: str, outlet_id: str):
        """Get product or raise ProductNotFound exception"""
        product = self.product_service.get_product(product_id, outlet_id)
        if product is None:
            raise ProductNotFound(product_id, outlet_id)
        return product
