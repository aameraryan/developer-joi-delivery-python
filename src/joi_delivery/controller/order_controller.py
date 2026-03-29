"""Controller for order endpoints"""
from fastapi import APIRouter, Depends, Path, Query
from http import HTTPStatus

from ..dependencies import get_order_service
from ..domain.order import Order
from ..service.order_service import OrderService
from .models import CheckoutRequest, UpdateOrderStatusRequest

router = APIRouter(prefix="/order", tags=["order"])


@router.post("/checkout", response_model=Order, status_code=HTTPStatus.CREATED)
def checkout(
    checkout_request: CheckoutRequest,
    order_service: OrderService = Depends(get_order_service)
):
    """Create an order from user's cart and initiate checkout"""
    order = order_service.checkout(checkout_request)
    return order


@router.get("/{order_id}", response_model=Order, status_code=HTTPStatus.OK)
def get_order(
    order_id: str = Path(..., description="Order ID"),
    order_service: OrderService = Depends(get_order_service)
):
    """Get order details by ID"""
    order = order_service.get_order(order_id)
    return order


@router.get("/user/{user_id}", response_model=list[Order], status_code=HTTPStatus.OK)
def get_user_orders(
    user_id: str = Path(..., description="User ID"),
    limit: int = Query(default=10, ge=1, le=100, description="Max number of orders to return"),
    order_service: OrderService = Depends(get_order_service)
):
    """Get all orders for a user"""
    orders = order_service.get_user_orders(user_id, limit=limit)
    return orders


@router.patch("/{order_id}/status", response_model=Order, status_code=HTTPStatus.OK)
def update_order_status(
    order_id: str = Path(..., description="Order ID"),
    request: UpdateOrderStatusRequest = None,
    order_service: OrderService = Depends(get_order_service)
):
    """Update order status (admin endpoint)"""
    order = order_service.update_order_status(order_id, request.new_status)
    return order


@router.post("/{order_id}/payment", response_model=Order, status_code=HTTPStatus.OK)
def process_payment(
    order_id: str = Path(..., description="Order ID"),
    order_service: OrderService = Depends(get_order_service)
):
    """Process payment for an order"""
    order = order_service.process_payment(order_id)
    return order


@router.patch("/{order_id}/delivered", response_model=Order, status_code=HTTPStatus.OK)
def mark_delivered(
    order_id: str = Path(..., description="Order ID"),
    order_service: OrderService = Depends(get_order_service)
):
    """Mark order as delivered (admin endpoint)"""
    order = order_service.mark_delivered(order_id)
    return order


@router.post("/{order_id}/cancel", response_model=Order, status_code=HTTPStatus.OK)
def cancel_order(
    order_id: str = Path(..., description="Order ID"),
    order_service: OrderService = Depends(get_order_service)
):
    """Cancel an order"""
    order = order_service.cancel_order(order_id)
    return order
