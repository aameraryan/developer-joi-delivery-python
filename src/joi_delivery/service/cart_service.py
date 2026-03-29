from http import HTTPStatus
from typing import Optional

from fastapi import HTTPException

from ..controller.models import AddProductRequest, CartProductInfo
from ..domain.cart import Cart
from ..domain.grocery_product import GroceryProduct
from ..repository.cart_repository import CartRepository
from ..service.product_service import ProductService
from ..service.user_service import UserService


class CartService:
    def __init__(
        self,
        user_service: UserService,
        product_service: ProductService,
        cart_repository: CartRepository,
    ):
        self.user_service = user_service
        self.product_service = product_service
        self.cart_repository = cart_repository
        self.db = cart_repository.db

    def add_product_to_cart_for_user(self, add_product_request: AddProductRequest) -> CartProductInfo:
        user = self.user_service.fetch_user_by_id(add_product_request.user_id)
        if not user:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail="User with given ID does not exist.",
            )

        cart = self.cart_repository.get_cart_by_user_id(user.user_id)
        if not cart:
            raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail="Cart not found.")

        product = self.product_service.get_product(add_product_request.product_id, add_product_request.outlet_id)
        if not product:
            raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail="Product with given ID does not exist.")

        self.cart_repository.add_product_to_cart(cart.cart_id, product.product_id)
        self.db.commit()

        updated_cart = self.cart_repository.get_cart_by_user_id(user.user_id)
        if not updated_cart:
            raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail="Cart not found after update.")

        return CartProductInfo(
            cart=updated_cart.to_json(),
            product=product.to_json(),
            selling_price=product.selling_price,
        )

    def get_cart_for_user(self, user_id: str) -> Optional[Cart]:
        user = self.user_service.fetch_user_by_id(user_id)
        if not user:
            return None

        return self.cart_repository.get_cart_by_user_id(user.user_id)

    def get_product_by_id(self, product_id: str) -> Optional[GroceryProduct]:
        return self.product_service.get_product_by_id(product_id)
