"""Controller for review endpoints"""
from fastapi import APIRouter, Depends, Path, Query
from http import HTTPStatus

from ..dependencies import get_review_service
from ..domain.review import Review
from ..service.review_service import ReviewService
from .models import ReviewRequest

router = APIRouter(prefix="/review", tags=["review"])


@router.post("", response_model=Review, status_code=HTTPStatus.CREATED)
def submit_review(
    review_request: ReviewRequest,
    outlet_id: str = Query(..., description="Outlet ID"),
    review_service: ReviewService = Depends(get_review_service)
):
    """Submit a review for a product"""
    review = review_service.submit_review(review_request, outlet_id)
    return review


@router.get("/product/{product_id}", status_code=HTTPStatus.OK)
def get_product_reviews(
    product_id: str = Path(..., description="Product ID"),
    limit: int = Query(default=20, ge=1, le=100, description="Max reviews per page"),
    offset: int = Query(default=0, ge=0, description="Pagination offset"),
    review_service: ReviewService = Depends(get_review_service)
):
    """Get all reviews for a product with pagination"""
    reviews, total = review_service.get_product_reviews(product_id, limit=limit, offset=offset)
    return {
        "product_id": product_id,
        "reviews": [r.to_json() for r in reviews],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/product/{product_id}/rating", status_code=HTTPStatus.OK)
def get_product_rating(
    product_id: str = Path(..., description="Product ID"),
    review_service: ReviewService = Depends(get_review_service)
):
    """Get average rating and statistics for a product"""
    rating_stats = review_service.get_product_rating(product_id)
    return rating_stats


@router.get("/user/{user_id}", response_model=list, status_code=HTTPStatus.OK)
def get_user_reviews(
    user_id: str = Path(..., description="User ID"),
    limit: int = Query(default=10, ge=1, le=100, description="Max reviews to return"),
    review_service: ReviewService = Depends(get_review_service)
):
    """Get all reviews submitted by a user"""
    reviews = review_service.get_user_reviews(user_id, limit=limit)
    return [r.to_json() for r in reviews]


@router.get("/recent", response_model=list, status_code=HTTPStatus.OK)
def get_recent_reviews(
    limit: int = Query(default=20, ge=1, le=100, description="Max recent reviews to return"),
    review_service: ReviewService = Depends(get_review_service)
):
    """Get most recent reviews across all products"""
    reviews = review_service.get_recent_reviews(limit=limit)
    return [r.to_json() for r in reviews]
