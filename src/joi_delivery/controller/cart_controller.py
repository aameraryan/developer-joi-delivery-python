from fastapi import APIRouter, Depends, Query, HTTPException

from ..dependencies import get_cart_service
from ..domain.cart import Cart
from ..service.cart_service import CartService
from .models import AddProductRequest, CartProductInfo

router = APIRouter(prefix="/cart", tags=["cart"])


@router.post("/product", response_model=CartProductInfo)
def add_product_to_cart(data: AddProductRequest, cart_service: CartService = Depends(get_cart_service)):
    product = cart_service.get_product_by_id(data.product_id)
    if not product:
        raise HTTPException(status_code=400, detail="Product with given ID does not exist.")

    result = cart_service.add_product_to_cart_for_user(data)
    return result


@router.get("/view", response_model=Cart)
def view_cart(user_id: str = Query(..., description="User ID"), cart_service: CartService = Depends(get_cart_service)):
    cart = cart_service.get_cart_for_user(user_id)

    return cart
