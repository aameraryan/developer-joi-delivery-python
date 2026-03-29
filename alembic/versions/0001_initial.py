from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# Alembic revision identifiers.
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "outlets",
        sa.Column("outlet_id", sa.String(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("outlet_type", sa.String(), nullable=True),
    )

    op.create_table(
        "users",
        sa.Column("user_id", sa.String(), primary_key=True, nullable=False),
        sa.Column("first_name", sa.String(), nullable=False),
        sa.Column("last_name", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("phone_number", sa.String(), nullable=False),
        sa.Column("username", sa.String(), nullable=True),
    )

    op.create_table(
        "grocery_products",
        sa.Column("product_id", sa.String(), primary_key=True, nullable=False),
        sa.Column("product_name", sa.String(), nullable=False),
        sa.Column("mrp", sa.Float(), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("threshold", sa.Integer(), nullable=False),
        sa.Column("available_stock", sa.Integer(), nullable=False),
        sa.Column("store_outlet_id", sa.String(), sa.ForeignKey("outlets.outlet_id"), nullable=False),
        sa.Column("selling_price", sa.Float(), nullable=True),
        sa.Column("expiry_date", sa.Integer(), nullable=True),
        sa.Column("discount", sa.Float(), nullable=True),
    )

    op.create_table(
        "carts",
        sa.Column("cart_id", sa.String(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.user_id"), nullable=False),
        sa.Column("outlet_id", sa.String(), sa.ForeignKey("outlets.outlet_id"), nullable=False),
    )

    op.create_table(
        "cart_items",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False, autoincrement=True),
        sa.Column("cart_id", sa.String(), sa.ForeignKey("carts.cart_id"), nullable=False),
        sa.Column("product_id", sa.String(), sa.ForeignKey("grocery_products.product_id"), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("cart_items")
    op.drop_table("carts")
    op.drop_table("grocery_products")
    op.drop_table("users")
    op.drop_table("outlets")

