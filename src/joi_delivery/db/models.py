from __future__ import annotations

from typing import Optional

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class OutletModel(Base):
    __tablename__ = "outlets"

    outlet_id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    outlet_type: Mapped[Optional[str]] = mapped_column(String, nullable=True)


class UserModel(Base):
    __tablename__ = "users"

    user_id: Mapped[str] = mapped_column(String, primary_key=True)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)
    phone_number: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[Optional[str]] = mapped_column(String, nullable=True)


class GroceryProductModel(Base):
    __tablename__ = "grocery_products"

    product_id: Mapped[str] = mapped_column(String, primary_key=True)
    product_name: Mapped[str] = mapped_column(String, nullable=False)
    mrp: Mapped[float] = mapped_column(Float, nullable=False)

    weight: Mapped[float] = mapped_column(Float, nullable=False)
    threshold: Mapped[int] = mapped_column(Integer, nullable=False)
    available_stock: Mapped[int] = mapped_column(Integer, nullable=False)

    store_outlet_id: Mapped[str] = mapped_column(ForeignKey("outlets.outlet_id"), nullable=False)

    selling_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    expiry_date: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    discount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    store: Mapped[OutletModel] = relationship("OutletModel")


class CartModel(Base):
    __tablename__ = "carts"

    cart_id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    outlet_id: Mapped[str] = mapped_column(ForeignKey("outlets.outlet_id"), nullable=False)


class CartItemModel(Base):
    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cart_id: Mapped[str] = mapped_column(ForeignKey("carts.cart_id"), nullable=False)
    product_id: Mapped[str] = mapped_column(ForeignKey("grocery_products.product_id"), nullable=False)

