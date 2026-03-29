from fastapi import APIRouter, Depends, Query
from http import HTTPStatus

from ..dependencies import get_cart_service
from ..domain.cart import Cart
from ..service.cart_service import CartService
from .models import AddProductRequest, CartProductInfo

router = APIRouter(prefix="/cart", tags=["cart"])


@router.post("/product", response_model=CartProductInfo, status_code=HTTPStatus.OK)
def add_product_to_cart(data: AddProductRequest, cart_service: CartService = Depends(get_cart_service)):
    """Add a product to cart with quantity and customizations. Aggregates duplicates."""
    result = cart_service.add_product_to_cart_for_user(data)
    return result


@router.get("/view", response_model=Cart, status_code=HTTPStatus.OK)
def view_cart(user_id: str = Query(..., description="User ID"), cart_service: CartService = Depends(get_cart_service)):
    """View user's cart with all items, quantities, and pricing"""
    cart = cart_service.get_cart_for_user(user_id)
    return cart


@router.delete("/product/{product_id}", status_code=HTTPStatus.NO_CONTENT)
def remove_product_from_cart(product_id: str, user_id: str = Query(...), cart_service: CartService = Depends(get_cart_service)):
    """Remove a product from user's cart"""
    cart_service.remove_product_from_cart(user_id, product_id)


@router.get("/total", status_code=HTTPStatus.OK)
def get_cart_total(user_id: str = Query(...), cart_service: CartService = Depends(get_cart_service)):
    """Get total price of user's cart"""
    total = cart_service.get_cart_total(user_id)
    return {"user_id": user_id, "total_price": total}
