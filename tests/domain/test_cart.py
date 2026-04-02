from joi_delivery.domain.cart import Cart
from joi_delivery.domain.cart_item import CartItem
from joi_delivery.domain.grocery_product import GroceryProduct
from joi_delivery.domain.grocery_store import GroceryStore


class TestCart:
    def setup_method(self):
        self.store = GroceryStore(name="Fresh Picks", outlet_id="store101")
        self.product = GroceryProduct(
            product_id="product101",
            product_name="Wheat Bread",
            mrp=10.5,
            weight=500,
            threshold=10,
            available_stock=30,
            store=self.store,
        )

    def test_cart_items_is_empty_by_default(self):
        cart = Cart(cart_id="cart101", outlet=self.store)

        assert cart.items == []

    def test_cart_holds_cart_items(self):
        cart = Cart(cart_id="cart101", outlet=self.store)
        item = CartItem(product=self.product, quantity=2, instructions="extra crispy")

        cart.items.append(item)

        assert len(cart.items) == 1
        assert cart.items[0].product == self.product
        assert cart.items[0].quantity == 2
        assert cart.items[0].instructions == "extra crispy"
