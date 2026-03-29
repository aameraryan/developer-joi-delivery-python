"""Custom exception types for the JOI Delivery application"""


class JOIDeliveryException(Exception):
    """Base exception for all JOI Delivery errors"""
    pass


class UserNotFound(JOIDeliveryException):
    """Raised when a user cannot be found"""
    def __init__(self, user_id: str):
        self.user_id = user_id
        super().__init__(f"User '{user_id}' not found")


class ProductNotFound(JOIDeliveryException):
    """Raised when a product cannot be found"""
    def __init__(self, product_id: str, outlet_id: str):
        self.product_id = product_id
        self.outlet_id = outlet_id
        super().__init__(f"Product '{product_id}' not found in outlet '{outlet_id}'")


class CartNotFound(JOIDeliveryException):
    """Raised when a cart cannot be found"""
    def __init__(self, user_id: str):
        self.user_id = user_id
        super().__init__(f"Cart not found for user '{user_id}'")


class OutletNotFound(JOIDeliveryException):
    """Raised when an outlet cannot be found"""
    def __init__(self, outlet_id: str):
        self.outlet_id = outlet_id
        super().__init__(f"Outlet '{outlet_id}' not found")


class InsufficientStock(JOIDeliveryException):
    """Raised when product stock is insufficient"""
    def __init__(self, product_id: str, available: int, requested: int):
        self.product_id = product_id
        self.available = available
        self.requested = requested
        super().__init__(
            f"Insufficient stock for product '{product_id}': "
            f"available {available}, requested {requested}"
        )


class InvalidQuantity(JOIDeliveryException):
    """Raised when quantity is invalid"""
    def __init__(self, quantity: int):
        self.quantity = quantity
        super().__init__(f"Invalid quantity: {quantity}. Must be greater than 0")


class OrderNotFound(JOIDeliveryException):
    """Raised when an order cannot be found"""
    def __init__(self, order_id: str):
        self.order_id = order_id
        super().__init__(f"Order '{order_id}' not found")


class InvalidOrderStatus(JOIDeliveryException):
    """Raised when order status transition is invalid"""
    def __init__(self, current_status: str, requested_status: str):
        self.current_status = current_status
        self.requested_status = requested_status
        super().__init__(
            f"Cannot transition from status '{current_status}' to '{requested_status}'"
        )
