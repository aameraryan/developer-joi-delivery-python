from __future__ import annotations

from sqlalchemy.orm import Session

from joi_delivery.db.models import GroceryProductModel, OutletModel
from joi_delivery.domain.grocery_product import GroceryProduct
from joi_delivery.domain.grocery_store import GroceryStore


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_product_id(self, product_id: str) -> GroceryProduct | None:
        row = self.db.get(GroceryProductModel, product_id)
        if not row:
            return None
        return self._to_domain(row)

    def get_by_product_and_outlet(self, product_id: str, outlet_id: str) -> GroceryProduct | None:
        row = (
            self.db.query(GroceryProductModel)
            .filter(GroceryProductModel.product_id == product_id, GroceryProductModel.store_outlet_id == outlet_id)
            .one_or_none()
        )
        if not row:
            return None
        return self._to_domain(row)

    def _to_domain(self, row: GroceryProductModel) -> GroceryProduct:
        outlet = self.db.get(OutletModel, row.store_outlet_id)
        if not outlet:
            # Should never happen if referential integrity is intact.
            raise ValueError(f"Missing outlet for product store_outlet_id={row.store_outlet_id}")

        store = GroceryStore(name=outlet.name, description=outlet.description, outlet_id=outlet.outlet_id)
        return GroceryProduct(
            product_id=row.product_id,
            product_name=row.product_name,
            mrp=row.mrp,
            weight=row.weight,
            threshold=row.threshold,
            available_stock=row.available_stock,
            selling_price=row.selling_price,
            expiry_date=row.expiry_date,
            discount=row.discount,
            store=store,
        )

