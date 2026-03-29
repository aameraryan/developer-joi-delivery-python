"""Service layer for managing product reviews and ratings"""
import uuid
from datetime import datetime
from typing import Optional

from ..controller.models import ReviewRequest
from ..domain.review import Review
from ..exceptions import UserNotFound, ProductNotFound
from ..service.product_service import ProductService
from ..service.user_service import UserService


class ReviewService:
    def __init__(self, user_service: UserService, product_service: ProductService, reviews_dict: dict = None):
        self.user_service = user_service
        self.product_service = product_service
        # Persistent store for reviews (in real system would be database)
        self.reviews = reviews_dict if reviews_dict is not None else {}
        # Index reviews by product_id for quick lookup
        self.reviews_by_product = {}

    def submit_review(self, review_request: ReviewRequest, outlet_id: str) -> Review:
        """Submit a review for a product"""
        # Validate user exists
        user = self.user_service.fetch_user_by_id(review_request.user_id)
        if user is None:
            raise UserNotFound(review_request.user_id)

        # Validate product exists
        product = self.product_service.get_product(review_request.product_id, outlet_id)
        if product is None:
            raise ProductNotFound(review_request.product_id, outlet_id)

        # Create review
        review = Review(
            review_id=self._generate_review_id(),
            user=user,
            product=product,
            rating=review_request.rating,
            comment=review_request.comment,
            created_at=datetime.now(),
            is_verified_purchase=review_request.is_verified_purchase,
        )

        # Store review
        self.reviews[review.review_id] = review

        # Index by product_id for quick lookup
        if product.product_id not in self.reviews_by_product:
            self.reviews_by_product[product.product_id] = []
        self.reviews_by_product[product.product_id].append(review)

        return review

    def get_product_reviews(
        self, product_id: str, limit: int = 20, offset: int = 0
    ) -> tuple[list[Review], int]:
        """Get reviews for a product with pagination"""
        reviews = self.reviews_by_product.get(product_id, [])
        # Sort by most recent first
        reviews = sorted(reviews, key=lambda r: r.created_at, reverse=True)
        total = len(reviews)
        paginated_reviews = reviews[offset : offset + limit]
        return paginated_reviews, total

    def get_product_rating(self, product_id: str) -> dict:
        """Get average rating and count for a product"""
        reviews = self.reviews_by_product.get(product_id, [])
        if not reviews:
            return {
                "product_id": product_id,
                "average_rating": 0.0,
                "review_count": 0,
                "rating_distribution": {},
            }

        ratings = [r.rating for r in reviews]
        average = sum(ratings) / len(ratings)

        # Calculate distribution
        distribution = {i: ratings.count(i) for i in range(1, 6)}

        return {
            "product_id": product_id,
            "average_rating": round(average, 2),
            "review_count": len(reviews),
            "rating_distribution": distribution,
        }

    def get_user_reviews(self, user_id: str, limit: int = 10) -> list[Review]:
        """Get all reviews submitted by a user"""
        # Validate user exists
        user = self.user_service.fetch_user_by_id(user_id)
        if user is None:
            raise UserNotFound(user_id)

        # Find all reviews by this user
        user_reviews = [
            review for review in self.reviews.values()
            if review.user.user_id == user_id
        ]
        # Sort by most recent first
        user_reviews = sorted(user_reviews, key=lambda r: r.created_at, reverse=True)
        return user_reviews[:limit]

    def get_recent_reviews(self, limit: int = 20) -> list[Review]:
        """Get most recent reviews across all products"""
        reviews = sorted(
            self.reviews.values(),
            key=lambda r: r.created_at,
            reverse=True
        )
        return reviews[:limit]

    def _generate_review_id(self) -> str:
        """Generate unique review ID"""
        return f"REV-{str(uuid.uuid4())[:12].upper()}"
