"""Tests for cart functionality with quantity and customization support"""
import pytest
from fastapi.testclient import TestClient
from joi_delivery.main import app
from joi_delivery.domain.grocery_product import GroceryProduct
from joi_delivery.domain.grocery_store import GroceryStore
from joi_delivery.domain.user import User
from joi_delivery.exceptions import UserNotFound, ProductNotFound, CartNotFound


class TestCartControllerWithQuantity:
    @pytest.fixture
    def client(self):
        return TestClient(app)

    @pytest.fixture(autouse=True)
    def setup(self, client):
        """Setup test data - ensure we're working with the default seed data"""
        # The app comes with pre-initialized data (user101, product101, etc.)
        pass

    def test_add_product_with_quantity_creates_single_cart_item(self, client):
        """Test that adding quantity 3 creates one cart item, not 3 duplicates"""
        response = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 3,
                "customizations": [],
            },
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify cart has one item with quantity 3
        assert len(data["cart"]["items"]) == 1
        assert data["cart"]["items"][0]["quantity"] == 3
        assert data["cart"]["items"][0]["product"]["product_id"] == "product101"

    def test_add_same_product_twice_aggregates_quantity(self, client):
        """Test that adding same product twice aggregates quantity instead of creating duplicates"""
        # Add product with quantity 2
        response1 = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 2,
                "customizations": [],
            },
        )
        assert response1.status_code == 200
        
        # Add same product again with quantity 3
        response2 = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 3,
                "customizations": [],
            },
        )
        assert response2.status_code == 200
        data = response2.json()
        
        # Verify cart still has ONE item with aggregated quantity (2+3=5)
        assert len(data["cart"]["items"]) == 1
        assert data["cart"]["items"][0]["quantity"] == 5

    def test_add_product_with_customizations(self, client):
        """Test that product customizations are preserved in cart"""
        response = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [
                    {
                        "option_name": "size",
                        "option_value": "large",
                        "additional_cost": 2.0,
                    }
                ],
            },
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify customizations are in the cart item
        item = data["cart"]["items"][0]
        assert len(item["customizations"]) == 1
        assert item["customizations"][0]["option_name"] == "size"
        assert item["customizations"][0]["option_value"] == "large"
        assert item["customizations"][0]["additional_cost"] == 2.0

    def test_cart_total_includes_customization_costs(self, client):
        """Test that cart total price includes customization extras"""
        # Add product with customization (product MRP=10.5, customization cost=2.0)
        response = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [
                    {"option_name": "add_extra", "option_value": "yes", "additional_cost": 2.0}
                ],
            },
        )
        assert response.status_code == 200
        data = response.json()
        
        # Cart total should be product price (10.5) + customization (2.0) = 12.5
        assert data["cart"]["total_price"] == 12.5

    def test_quantity_validation_rejects_zero(self, client):
        """Test that quantity=0 is rejected"""
        response = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 0,
                "customizations": [],
            },
        )
        assert response.status_code == 422  # Validation error

    def test_quantity_validation_rejects_negative(self, client):
        """Test that negative quantity is rejected"""
        response = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": -5,
                "customizations": [],
            },
        )
        assert response.status_code == 422  # Validation error

    def test_view_cart_shows_aggregated_items(self, client):
        """Test that viewing cart shows quantities correctly"""
        # Add product twice
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 2,
                "customizations": [],
            },
        )
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 3,
                "customizations": [],
            },
        )
        
        # View cart
        response = client.get("/cart/view?user_id=user101")
        assert response.status_code == 200
        data = response.json()
        
        # Should have 1 item with quantity 5
        assert data["item_count"] == 5
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 5

    def test_add_product_to_nonexistent_user_raises_error(self, client):
        """Test that adding to cart for nonexistent user raises error"""
        response = client.post(
            "/cart/product",
            json={
                "user_id": "nonexistent_user",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        assert response.status_code == 404
        assert response.json()["error_code"] == "USER_NOT_FOUND"

    def test_add_nonexistent_product_raises_error(self, client):
        """Test that adding nonexistent product raises error"""
        response = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "nonexistent_product",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        assert response.status_code == 404
        assert response.json()["error_code"] == "PRODUCT_NOT_FOUND"

    def test_get_cart_total_endpoint(self, client):
        """Test the dedicated cart total endpoint"""
        # Add product to cart
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 2,
                "customizations": [],
            },
        )
        
        # Get total
        response = client.get("/cart/total?user_id=user101")
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == "user101"
        # 2 items × 10.5 price per item = 21.0
        assert data["total_price"] == 21.0

    def test_remove_product_from_cart(self, client):
        """Test removing a product from cart"""
        # Add product to cart
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 2,
                "customizations": [],
            },
        )
        
        # Remove product
        response = client.delete("/cart/product/product101?user_id=user101")
        assert response.status_code == 204
        
        # Verify cart is now empty
        view_response = client.get("/cart/view?user_id=user101")
        assert len(view_response.json()["items"]) == 0
