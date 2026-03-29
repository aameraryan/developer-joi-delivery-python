from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from joi_delivery.db.models import CartModel, GroceryProductModel, OutletModel, UserModel
from joi_delivery.generator.app_initializer import initialize_data


def seed_database_if_empty(db: Session) -> None:
    """
    Seeds the database from your current in-memory seed data.

    This is meant for local/dev/test to bootstrap without needing Alembic migrations yet.
    """

    users_count = db.execute(select(func.count(UserModel.user_id))).scalar_one()
    products_count = db.execute(select(func.count(GroceryProductModel.product_id))).scalar_one()
    if users_count > 0 and products_count > 0:
        return

    seed_data = initialize_data()

    users_by_id = {user.user_id: user for user in seed_data["users"]}
    outlets = seed_data["stores"]
    products = seed_data["grocery_products"]
    carts_for_users = seed_data["cart_for_users"]

    db.add_all(
        [
            OutletModel(
                outlet_id=store.outlet_id,
                name=store.name,
                description=store.description,
                outlet_type="grocery",
            )
            for store in outlets
        ]
    )

    db.add_all(
        [
            UserModel(
                user_id=user.user_id,
                first_name=user.first_name,
                last_name=user.last_name,
                email=user.email,
                phone_number=user.phone_number,
                username=user.username,
            )
            for user in users_by_id.values()
        ]
    )

    db.add_all(
        [
            GroceryProductModel(
                product_id=product.product_id,
                product_name=product.product_name,
                mrp=product.mrp,
                weight=product.weight,
                threshold=product.threshold,
                available_stock=product.available_stock,
                store_outlet_id=product.store.outlet_id,  # generator seed always sets this
                selling_price=product.selling_price,
                expiry_date=product.expiry_date,
                discount=product.discount,
            )
            for product in products
        ]
    )

    # Only create carts for users we actually seeded (e.g. `user102` is present in cart_for_users but not users).
    for user_id_key, cart in carts_for_users.items():
        if user_id_key not in users_by_id:
            continue

        if cart.outlet is None:
            continue

        db.add(
            CartModel(
                cart_id=cart.cart_id,
                user_id=user_id_key,
                outlet_id=cart.outlet.outlet_id,
            )
        )

    db.commit()

