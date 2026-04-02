from joi_delivery.domain.cart_item import CartItem
from joi_delivery.domain.grocery_product import GroceryProduct
from joi_delivery.domain.grocery_store import GroceryStore


class TestCartItem:
    def test_cart_item_holds_product_quantity_and_instructions(self):
        store = GroceryStore(name="Fresh Picks", outlet_id="store101")
        product = GroceryProduct(
            product_id="product101",
            product_name="Wheat Bread",
            mrp=10.5,
            weight=500,
            threshold=10,
            available_stock=30,
            store=store,
        )

        cart_item = CartItem(product=product, quantity=2, instructions="no salt please")

        assert cart_item.product == product
        assert cart_item.quantity == 2
        assert cart_item.instructions == "no salt please"

    def test_cart_item_instructions_are_optional(self):
        store = GroceryStore(name="Fresh Picks", outlet_id="store101")
        product = GroceryProduct(
            product_id="product101",
            product_name="Wheat Bread",
            mrp=10.5,
            weight=500,
            threshold=10,
            available_stock=30,
            store=store,
        )

        cart_item = CartItem(product=product, quantity=1)

        assert cart_item.instructions is None
