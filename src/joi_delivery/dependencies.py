from fastapi import Depends
from sqlalchemy.orm import Session

from joi_delivery.db.session import get_db
from joi_delivery.repository.cart_repository import CartRepository
from joi_delivery.repository.product_repository import ProductRepository
from joi_delivery.repository.user_repository import UserRepository
from joi_delivery.service.cart_service import CartService
from joi_delivery.service.product_service import ProductService
from joi_delivery.service.user_service import UserService


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(user_repo=UserRepository(db))


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(product_repo=ProductRepository(db))


def get_cart_service(db: Session = Depends(get_db)) -> CartService:
    user_service = UserService(user_repo=UserRepository(db))
    product_service = ProductService(product_repo=ProductRepository(db))
    cart_repository = CartRepository(db)
    return CartService(user_service=user_service, product_service=product_service, cart_repository=cart_repository)
