from joi_delivery.controller.models import AddProductRequest
from joi_delivery.domain.cart import Cart
from joi_delivery.domain.cart_item import CartItem
from joi_delivery.domain.grocery_product import GroceryProduct
from joi_delivery.domain.grocery_store import GroceryStore
from joi_delivery.domain.user import User
from joi_delivery.service.cart_service import CartService
from joi_delivery.service.product_service import ProductService
from joi_delivery.service.user_service import UserService


class TestCartService:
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
        self.user = User(
            user_id="user101",
            first_name="John",
            last_name="Doe",
            email="john.doe@gmail.com",
            phone_number="123456789",
        )
        self.cart = Cart(cart_id="cart101", outlet=self.store, user=self.user)

        user_service = UserService(users=[self.user])
        product_service = ProductService(products=[self.product])
        self.cart_service = CartService(
            user_service=user_service,
            product_service=product_service,
            cart_for_users={"user101": self.cart},
        )

    def test_adds_cart_item_with_quantity_and_instructions_to_cart(self):
        request = AddProductRequest(
            user_id="user101",
            product_id="product101",
            outlet_id="store101",
            quantity=3,
            instructions="extra sauce",
        )

        self.cart_service.add_product_to_cart_for_user(request)

        assert len(self.cart.items) == 1
        cart_item = self.cart.items[0]
        assert isinstance(cart_item, CartItem)
        assert cart_item.product == self.product
        assert cart_item.quantity == 3
        assert cart_item.instructions == "extra sauce"

    def test_adds_cart_item_without_instructions(self):
        request = AddProductRequest(
            user_id="user101",
            product_id="product101",
            outlet_id="store101",
            quantity=1,
        )

        self.cart_service.add_product_to_cart_for_user(request)

        assert self.cart.items[0].instructions is None

    def test_add_product_response_includes_quantity_and_instructions(self):
        request = AddProductRequest(
            user_id="user101",
            product_id="product101",
            outlet_id="store101",
            quantity=2,
            instructions="gluten free",
        )

        result = self.cart_service.add_product_to_cart_for_user(request)

        assert result.quantity == 2
        assert result.instructions == "gluten free"
