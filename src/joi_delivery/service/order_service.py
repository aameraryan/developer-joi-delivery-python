"""Service layer for order management and checkout"""
from datetime import datetime, timedelta
from typing import Optional
import uuid

from ..controller.models import CheckoutRequest, UpdateOrderStatusRequest
from ..domain.order import Order, OrderStatus, PaymentStatus
from ..exceptions import UserNotFound, CartNotFound, OrderNotFound
from ..service.cart_service import CartService
from ..service.user_service import UserService


class OrderService:
    def __init__(self, user_service: UserService, cart_service: CartService, orders_dict: dict = None):
        self.user_service = user_service
        self.cart_service = cart_service
        # Persistent store for orders (in real system would be database)
        self.orders = orders_dict if orders_dict is not None else {}

    def checkout(self, checkout_request: CheckoutRequest) -> Order:
        """Create an order from user's cart"""
        # Validate user exists
        user = self.user_service.fetch_user_by_id(checkout_request.user_id)
        if user is None:
            raise UserNotFound(checkout_request.user_id)

        # Get user's cart
        cart = self.cart_service.get_cart_for_user(checkout_request.user_id)
        if not cart or not cart.items:
            raise CartNotFound(checkout_request.user_id)

        # Create order from cart
        order = Order(
            order_id=self._generate_order_id(),
            user=user,
            outlet=cart.outlet,
            items=cart.items.copy(),  # Copy items from cart
            status=OrderStatus.PENDING,
            payment_status=PaymentStatus.PENDING,
            created_at=datetime.now(),
            estimated_delivery=datetime.now() + timedelta(minutes=45),  # Default 45 min delivery
            delivery_address=checkout_request.delivery_address,
            special_instructions=checkout_request.special_instructions,
        )

        # Store order
        self.orders[order.order_id] = order

        # Clear user's cart after checkout
        self.cart_service.clear_cart_for_user(checkout_request.user_id)

        return order

    def get_order(self, order_id: str) -> Order:
        """Get order by ID"""
        order = self.orders.get(order_id)
        if order is None:
            raise OrderNotFound(order_id)
        return order

    def get_user_orders(self, user_id: str, limit: int = 10) -> list[Order]:
        """Get orders for a user"""
        # Validate user exists
        user = self.user_service.fetch_user_by_id(user_id)
        if user is None:
            raise UserNotFound(user_id)

        # Filter orders for this user
        user_orders = [
            order for order in self.orders.values()
            if order.user.user_id == user_id
        ]
        # Return most recent first, with limit
        return sorted(user_orders, key=lambda o: o.created_at, reverse=True)[:limit]

    def update_order_status(self, order_id: str, new_status: str) -> Order:
        """Update order status"""
        order = self.get_order(order_id)  # Will raise OrderNotFound if not exists

        try:
            status_enum = OrderStatus(new_status)
        except ValueError:
            valid_statuses = [s.value for s in OrderStatus]
            raise ValueError(f"Invalid status '{new_status}'. Valid options: {valid_statuses}")

        order.update_status(status_enum)
        return order

    def process_payment(self, order_id: str) -> Order:
        """Process payment for order"""
        order = self.get_order(order_id)  # Will raise OrderNotFound if not exists

        # Simulate payment processing
        order.payment_status = PaymentStatus.PROCESSING
        # For demo: assume success
        order.payment_status = PaymentStatus.SUCCESS
        # Move order to confirmed
        if order.status == OrderStatus.PENDING:
            order.update_status(OrderStatus.CONFIRMED)

        return order

    def mark_delivered(self, order_id: str) -> Order:
        """Mark order as delivered"""
        order = self.get_order(order_id)
        order.update_status(OrderStatus.DELIVERED)
        return order

    def cancel_order(self, order_id: str) -> Order:
        """Cancel an order"""
        order = self.get_order(order_id)

        if not order.can_be_cancelled():
            raise ValueError(
                f"Cannot cancel order in status '{order.status.value}'. "
                f"Order can only be cancelled in PENDING or CONFIRMED status."
            )

        order.update_status(OrderStatus.CANCELLED)
        # Refund payment if it was processed
        if order.payment_status == PaymentStatus.SUCCESS:
            order.payment_status = PaymentStatus.REFUNDED

        return order

    def _generate_order_id(self) -> str:
        """Generate unique order ID"""
        return f"ORD-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
