from pydantic import BaseModel, Field, field_validator
from typing import Optional


class CustomizationRequest(BaseModel):
    """Model for product customization options"""
    option_name: str = Field(..., description="Name of customization option (e.g., 'spice level')")
    option_value: str = Field(..., description="Value of customization option (e.g., 'mild')")
    additional_cost: float = Field(default=0.0, description="Additional cost for this customization")


class AddProductRequest(BaseModel):
    user_id: str = Field(..., description="User ID", min_length=1)
    product_id: str = Field(..., description="Product ID", min_length=1)
    outlet_id: str = Field(..., description="Outlet ID", min_length=1)
    quantity: int = Field(default=1, description="Quantity to add to cart", gt=0)
    customizations: list[CustomizationRequest] = Field(default_factory=list, description="Product customizations")

    @field_validator('quantity')
    @classmethod
    def validate_quantity(cls, v):
        if v < 1:
            raise ValueError("Quantity must be at least 1")
        if v > 100:
            raise ValueError("Quantity cannot exceed 100")
        return v


class CartProductInfo(BaseModel):
    cart: dict
    product: dict
    selling_price: float | None = None


class CheckoutRequest(BaseModel):
    """Request to checkout and create an order"""
    user_id: str = Field(..., description="User ID", min_length=1)
    outlet_id: str = Field(..., description="Outlet ID", min_length=1)
    delivery_address: str = Field(..., description="Delivery address")
    special_instructions: Optional[str] = Field(default=None, description="Special instructions for delivery")


class UpdateOrderStatusRequest(BaseModel):
    """Request to update order status"""
    new_status: str = Field(..., description="New order status (pending, confirmed, shipped, delivered, cancelled)")


class PaymentRequest(BaseModel):
    """Request to process payment for an order"""
    order_id: str = Field(..., description="Order ID", min_length=1)
    payment_method: str = Field(..., description="Payment method (card, wallet, upi, cash)")
    amount: float = Field(..., description="Payment amount", gt=0)


class PaymentResponse(BaseModel):
    """Response from payment processing"""
    order_id: str
    payment_status: str
    transaction_id: Optional[str] = None
    message: str


class ReviewRequest(BaseModel):
    """Request to submit a review"""
    user_id: str = Field(..., description="User ID", min_length=1)
    product_id: str = Field(..., description="Product ID", min_length=1)
    rating: int = Field(..., description="Rating from 1-5")
    comment: str = Field(..., description="Review comment", min_length=1, max_length=500)
    is_verified_purchase: bool = Field(default=False, description="Is this a verified purchase?")

    @field_validator('rating')
    @classmethod
    def validate_rating(cls, v):
        if not (1 <= v <= 5):
            raise ValueError("Rating must be between 1 and 5")
        return v
