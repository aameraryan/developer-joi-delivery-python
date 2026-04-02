from pydantic import BaseModel, Field


class AddProductRequest(BaseModel):
    user_id: str = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID")
    outlet_id: str = Field(..., description="Outlet ID")
    quantity: int = Field(default=1, description="Number of units")
    instructions: str | None = Field(default=None, description="Customization instructions")


class CartProductInfo(BaseModel):
    cart: dict
    product: dict
    selling_price: float | None = None
    quantity: int
    instructions: str | None = None
