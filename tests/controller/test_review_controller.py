"""Tests for review functionality including ratings and feedback"""
import pytest
from fastapi.testclient import TestClient
from joi_delivery.main import app


class TestReviewController:
    @pytest.fixture
    def client(self):
        return TestClient(app)

    def test_submit_review_success(self, client):
        """Test successfully submitting a product review"""
        response = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "rating": 4,
                "comment": "Great product, very fresh!",
                "is_verified_purchase": True,
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "review_id" in data
        assert data["rating"] == 4
        assert data["comment"] == "Great product, very fresh!"
        assert data["is_verified_purchase"] is True
        assert data["product"]["product_id"] == "product101"

    def test_review_validation_rejects_invalid_rating(self, client):
        """Test that invalid ratings are rejected"""
        # Test rating 0 (too low)
        response = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "rating": 0,
                "comment": "Bad",
            },
        )
        assert response.status_code == 422
        
        # Test rating 6 (too high)
        response = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "rating": 6,
                "comment": "Good",
            },
        )
        assert response.status_code == 422

    def test_review_validation_requires_comment(self, client):
        """Test that empty comment is rejected"""
        response = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "rating": 5,
                "comment": "",
            },
        )
        assert response.status_code == 422

    def test_get_product_reviews(self, client):
        """Test retrieving all reviews for a product"""
        # Submit multiple reviews
        for i in range(3):
            client.post(
                "/review?outlet_id=store101",
                json={
                    "user_id": "user101",
                    "product_id": "product101",
                    "rating": 5 - i,
                    "comment": f"Review {i+1}",
                },
            )
        
        # Get product reviews
        response = client.get("/review/product/product101")
        assert response.status_code == 200
        data = response.json()
        
        assert data["product_id"] == "product101"
        assert len(data["reviews"]) == 3
        assert data["total"] == 3

    def test_product_reviews_pagination(self, client):
        """Test pagination of product reviews"""
        # Submit 15 reviews
        for i in range(15):
            client.post(
                "/review?outlet_id=store101",
                json={
                    "user_id": "user101",
                    "product_id": "product101",
                    "rating": 4,
                    "comment": f"Review {i+1}",
                },
            )
        
        # Get first page (limit=10, offset=0)
        response1 = client.get("/review/product/product101?limit=10&offset=0")
        data1 = response1.json()
        assert len(data1["reviews"]) == 10
        assert data1["total"] == 15
        
        # Get second page (limit=10, offset=10)
        response2 = client.get("/review/product/product101?limit=10&offset=10")
        data2 = response2.json()
        assert len(data2["reviews"]) == 5

    def test_get_product_rating_average(self, client):
        """Test getting average rating for a product"""
        # Submit reviews with different ratings
        ratings = [5, 4, 3, 5, 4]
        for rating in ratings:
            client.post(
                "/review?outlet_id=store101",
                json={
                    "user_id": "user101",
                    "product_id": "product101",
                    "rating": rating,
                    "comment": f"Rating {rating} stars",
                },
            )
        
        # Get rating stats
        response = client.get("/review/product/product101/rating")
        assert response.status_code == 200
        data = response.json()
        
        assert data["product_id"] == "product101"
        assert data["review_count"] == 5
        # Average of [5,4,3,5,4] = 21/5 = 4.2
        assert data["average_rating"] == 4.2
        
        # Verify rating distribution
        assert data["rating_distribution"]["3"] == 1
        assert data["rating_distribution"]["4"] == 2
        assert data["rating_distribution"]["5"] == 2

    def test_get_rating_for_product_with_no_reviews(self, client):
        """Test getting rating for product with no reviews"""
        response = client.get("/review/product/product999/rating")
        assert response.status_code == 200
        data = response.json()
        
        assert data["product_id"] == "product999"
        assert data["average_rating"] == 0.0
        assert data["review_count"] == 0

    def test_get_user_reviews(self, client):
        """Test getting all reviews by a user"""
        # Submit reviews from user101
        for i in range(3):
            client.post(
                "/review?outlet_id=store101",
                json={
                    "user_id": "user101",
                    "product_id": "product101",
                    "rating": 4 + i,
                    "comment": f"User101 review {i+1}",
                },
            )
        
        # Get user's reviews
        response = client.get("/review/user/user101")
        assert response.status_code == 200
        reviews = response.json()
        
        assert len(reviews) == 3
        for review in reviews:
            assert review["user"]["user_id"] == "user101"

    def test_get_user_reviews_nonexistent_user(self, client):
        """Test that getting reviews for nonexistent user raises error"""
        response = client.get("/review/user/nonexistent_user")
        assert response.status_code == 404
        assert response.json()["error_code"] == "USER_NOT_FOUND"

    def test_get_recent_reviews(self, client):
        """Test getting most recent reviews globally"""
        # Submit reviews
        for i in range(5):
            client.post(
                "/review?outlet_id=store101",
                json={
                    "user_id": "user101",
                    "product_id": "product101",
                    "rating": 4,
                    "comment": f"Review {i+1}",
                },
            )
        
        # Get recent reviews
        response = client.get("/review/recent?limit=3")
        assert response.status_code == 200
        reviews = response.json()
        
        # Should return 3 most recent (limit=3)
        assert len(reviews) == 3

    def test_submit_review_nonexistent_user(self, client):
        """Test that submitting review with nonexistent user fails"""
        response = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "nonexistent_user",
                "product_id": "product101",
                "rating": 4,
                "comment": "This should fail",
            },
        )
        
        assert response.status_code == 404
        assert response.json()["error_code"] == "USER_NOT_FOUND"

    def test_submit_review_nonexistent_product(self, client):
        """Test that submitting review for nonexistent product fails"""
        response = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "nonexistent_product",
                "rating": 4,
                "comment": "This should fail",
            },
        )
        
        assert response.status_code == 404
        assert response.json()["error_code"] == "PRODUCT_NOT_FOUND"

    def test_verified_purchase_flag(self, client):
        """Test that verified_purchase flag is preserved"""
        # Submit verified purchase review
        response1 = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "rating": 5,
                "comment": "Verified purchase review",
                "is_verified_purchase": True,
            },
        )
        assert response1.json()["is_verified_purchase"] is True
        
        # Submit unverified review
        response2 = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "rating": 3,
                "comment": "Unverified review",
                "is_verified_purchase": False,
            },
        )
        assert response2.json()["is_verified_purchase"] is False

    def test_review_timestamps(self, client):
        """Test that review timestamps are set correctly"""
        response = client.post(
            "/review?outlet_id=store101",
            json={
                "user_id": "user101",
                "product_id": "product101",
                "rating": 4,
                "comment": "Test review",
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "created_at" in data
        # Verify it's ISO format
        assert "T" in data["created_at"]
