from __future__ import annotations

from sqlalchemy.orm import Session

from joi_delivery.db.models import CartItemModel, CartModel, OutletModel
from joi_delivery.domain.cart import Cart
from joi_delivery.domain.grocery_store import GroceryStore
from joi_delivery.domain.product import Product
from joi_delivery.repository.product_repository import ProductRepository
from joi_delivery.repository.user_repository import UserRepository


class CartRepository:
    def __init__(self, db: Session):
        self.db = db
        self._user_repository = UserRepository(db)
        self._product_repository = ProductRepository(db)

    def get_cart_by_user_id(self, user_id: str) -> Cart | None:
        cart_row = self.db.query(CartModel).filter(CartModel.user_id == user_id).one_or_none()
        if not cart_row:
            return None

        user = self._user_repository.get_by_id(user_id)
        if not user:
            # Match in-memory behavior: if the user doesn't exist, cart shouldn't be returned either.
            return None

        outlet_row = self.db.get(OutletModel, cart_row.outlet_id)
        if not outlet_row:
            raise ValueError(f"Missing outlet for cart.outlet_id={cart_row.outlet_id}")

        outlet = GroceryStore(
            name=outlet_row.name,
            description=outlet_row.description,
            outlet_id=outlet_row.outlet_id,
        )

        cart_items = (
            self.db.query(CartItemModel)
            .filter(CartItemModel.cart_id == cart_row.cart_id)
            .order_by(CartItemModel.id.asc())
            .all()
        )

        products: list[Product] = []
        for item in cart_items:
            product = self._product_repository.get_by_product_id(item.product_id)
            if product:
                products.append(product)

        return Cart(cart_id=cart_row.cart_id, outlet=outlet, products=products, user=user)

    def add_product_to_cart(self, cart_id: str, product_id: str) -> None:
        self.db.add(CartItemModel(cart_id=cart_id, product_id=product_id))
        self.db.flush()

