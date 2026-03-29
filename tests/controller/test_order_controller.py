"""Tests for order functionality including checkout and status tracking"""
import pytest
from fastapi.testclient import TestClient
from joi_delivery.main import app
from joi_delivery.domain.order import OrderStatus, PaymentStatus


class TestOrderController:
    @pytest.fixture
    def client(self):
        return TestClient(app)

    def test_checkout_creates_order_from_cart(self, client):
        """Test that checkout converts cart into order"""
        # First add product to cart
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
        
        # Checkout
        response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St, Apt 4B",
                "special_instructions": "Leave at door",
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        
        # Verify order created with correct details
        assert "order_id" in data
        assert data["status"] == "pending"
        assert data["payment_status"] == "pending"
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 2
        assert data["delivery_address"] == "123 Main St, Apt 4B"
        assert data["special_instructions"] == "Leave at door"

    def test_checkout_clears_cart(self, client):
        """Test that checkout clears user's cart"""
        # Add product to cart
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        
        # Checkout
        client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        
        # Verify cart is empty
        cart_response = client.get("/cart/view?user_id=user101")
        assert len(cart_response.json()["items"]) == 0

    def test_checkout_fails_with_empty_cart(self, client):
        """Test that checkout fails if cart is empty"""
        response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        
        assert response.status_code == 404
        assert response.json()["error_code"] == "CART_NOT_FOUND"

    def test_get_order_by_id(self, client):
        """Test retrieving order by ID"""
        # Create order
        add_response = client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        
        checkout_response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        order_id = checkout_response.json()["order_id"]
        
        # Get order
        response = client.get(f"/order/{order_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["order_id"] == order_id
        assert data["status"] == "pending"

    def test_get_nonexistent_order_fails(self, client):
        """Test that getting nonexistent order returns 404"""
        response = client.get("/order/NONEXISTENT")
        assert response.status_code == 404
        assert response.json()["error_code"] == "ORDER_NOT_FOUND"

    def test_get_user_orders(self, client):
        """Test getting all orders for a user"""
        # Create orders for user101
        for i in range(3):
            client.post(
                "/cart/product",
                json={
                    "user_id": "user101",
                    "product_id": "product101",
                    "outlet_id": "store101",
                    "quantity": 1,
                    "customizations": [],
                },
            )
            client.post(
                "/order/checkout",
                json={
                    "user_id": "user101",
                    "outlet_id": "store101",
                    "delivery_address": "123 Main St",
                },
            )
        
        # Get user orders
        response = client.get("/order/user/user101")
        assert response.status_code == 200
        orders = response.json()
        assert len(orders) == 3
        # Verify all belong to user101
        for order in orders:
            assert order["user"]["user_id"] == "user101"

    def test_update_order_status(self, client):
        """Test updating order status"""
        # Create order
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        checkout_response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        order_id = checkout_response.json()["order_id"]
        
        # Update status to confirmed
        response = client.patch(
            f"/order/{order_id}/status",
            json={"new_status": "confirmed"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "confirmed"
        # Verify status is in history
        assert any(s["status"] == "confirmed" for s in data["status_history"])

    def test_order_status_history_tracks_changes(self, client):
        """Test that order status history records all changes"""
        # Create order
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        checkout_response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        order_id = checkout_response.json()["order_id"]
        
        # Update status multiple times
        client.patch(f"/order/{order_id}/status", json={"new_status": "confirmed"})
        client.patch(f"/order/{order_id}/status", json={"new_status": "shipped"})
        client.patch(f"/order/{order_id}/status", json={"new_status": "delivered"})
        
        # Get order
        response = client.get(f"/order/{order_id}")
        data = response.json()
        
        # Verify all statuses are in history
        statuses = [s["status"] for s in data["status_history"]]
        assert "pending" in statuses
        assert "confirmed" in statuses
        assert "shipped" in statuses
        assert "delivered" in statuses

    def test_process_payment(self, client):
        """Test payment processing"""
        # Create order
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        checkout_response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        order_id = checkout_response.json()["order_id"]
        
        # Process payment
        response = client.post(f"/order/{order_id}/payment")
        
        assert response.status_code == 200
        data = response.json()
        assert data["payment_status"] == "success"
        # Payment success should move order to confirmed
        assert data["status"] == "confirmed"

    def test_mark_delivered(self, client):
        """Test marking order as delivered"""
        # Create order
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        checkout_response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        order_id = checkout_response.json()["order_id"]
        
        # Mark as delivered
        response = client.patch(f"/order/{order_id}/delivered")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "delivered"

    def test_cancel_order(self, client):
        """Test cancelling an order"""
        # Create order
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        checkout_response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        order_id = checkout_response.json()["order_id"]
        
        # Cancel order
        response = client.post(f"/order/{order_id}/cancel")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "cancelled"

    def test_cannot_cancel_shipped_order(self, client):
        """Test that shipped orders cannot be cancelled"""
        # Create and update order to shipped status
        client.post(
            "/cart/product",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "outlet_id": "store101",
                "quantity": 1,
                "customizations": [],
            },
        )
        checkout_response = client.post(
            "/order/checkout",
            json={
                "user_id": "user101",
                "outlet_id": "store101",
                "delivery_address": "123 Main St",
            },
        )
        order_id = checkout_response.json()["order_id"]
        
        # Update to shipped
        client.patch(f"/order/{order_id}/status", json={"new_status": "shipped"})
        
        # Try to cancel
        response = client.post(f"/order/{order_id}/cancel")
        
        assert response.status_code == 500  # Should fail
