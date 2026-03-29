from typing import Optional

from ..domain.grocery_product import GroceryProduct
from ..repository.product_repository import ProductRepository


class ProductService:
    def __init__(self, product_repo: ProductRepository):
        self.product_repo = product_repo

    def get_product(self, product_id: str, outlet_id: str) -> Optional[GroceryProduct]:
        return self.product_repo.get_by_product_and_outlet(product_id, outlet_id)

    def get_product_by_id(self, product_id: str) -> Optional[GroceryProduct]:
        return self.product_repo.get_by_product_id(product_id)
