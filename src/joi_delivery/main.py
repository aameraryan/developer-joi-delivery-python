from http import HTTPStatus

import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from loguru import logger
from starlette.responses import JSONResponse

from joi_delivery.exceptions import (
    JOIDeliveryException,
    UserNotFound,
    ProductNotFound,
    CartNotFound,
    OutletNotFound,
    OrderNotFound,
    InvalidQuantity,
)
from joi_delivery.generator.app_initializer import initialize_data
from joi_delivery.router import router
from joi_delivery.service.cart_service import CartService
from joi_delivery.service.order_service import OrderService
from joi_delivery.service.product_service import ProductService
from joi_delivery.service.review_service import ReviewService
from joi_delivery.service.user_service import UserService


def create_app() -> FastAPI:
    app = FastAPI(
        title="JOI Delivery",
        description="A thoughtful, technology-first food and grocery delivery platform",
        version="0.1.0",
    )

    app.include_router(router)

    # Initialize services with static seed data
    seed_data = initialize_data()

    app.state.user_service = UserService(users=seed_data["users"])
    app.state.product_service = ProductService(products=seed_data["grocery_products"])
    app.state.cart_service = CartService(
        user_service=app.state.user_service,
        product_service=app.state.product_service,
        cart_for_users=seed_data["cart_for_users"],
    )
    app.state.order_service = OrderService(
        user_service=app.state.user_service,
        cart_service=app.state.cart_service,
    )
    app.state.review_service = ReviewService(
        user_service=app.state.user_service,
        product_service=app.state.product_service,
    )

    logger.info("Services initialized with static seed data")

    @app.exception_handler(RequestValidationError)
    async def custom_validation_exception_handler(request, e):
        exc_str = f"{e}".replace("\n", " ").replace("   ", " ")
        logger.warning(f"{request}: {exc_str}")
        content = {"message": exc_str, "data": None, "error_code": "VALIDATION_ERROR"}
        return JSONResponse(content=content, status_code=HTTPStatus.UNPROCESSABLE_ENTITY)

    @app.exception_handler(UserNotFound)
    async def user_not_found_handler(request, exc: UserNotFound):
        logger.warning(f"User not found: {exc.user_id}")
        content = {"message": str(exc), "error_code": "USER_NOT_FOUND", "user_id": exc.user_id}
        return JSONResponse(content=content, status_code=HTTPStatus.NOT_FOUND)

    @app.exception_handler(ProductNotFound)
    async def product_not_found_handler(request, exc: ProductNotFound):
        logger.warning(f"Product not found: {exc.product_id} in outlet {exc.outlet_id}")
        content = {
            "message": str(exc),
            "error_code": "PRODUCT_NOT_FOUND",
            "product_id": exc.product_id,
            "outlet_id": exc.outlet_id,
        }
        return JSONResponse(content=content, status_code=HTTPStatus.NOT_FOUND)

    @app.exception_handler(CartNotFound)
    async def cart_not_found_handler(request, exc: CartNotFound):
        logger.warning(f"Cart not found for user: {exc.user_id}")
        content = {"message": str(exc), "error_code": "CART_NOT_FOUND", "user_id": exc.user_id}
        return JSONResponse(content=content, status_code=HTTPStatus.NOT_FOUND)

    @app.exception_handler(OutletNotFound)
    async def outlet_not_found_handler(request, exc: OutletNotFound):
        logger.warning(f"Outlet not found: {exc.outlet_id}")
        content = {"message": str(exc), "error_code": "OUTLET_NOT_FOUND", "outlet_id": exc.outlet_id}
        return JSONResponse(content=content, status_code=HTTPStatus.NOT_FOUND)

    @app.exception_handler(OrderNotFound)
    async def order_not_found_handler(request, exc: OrderNotFound):
        logger.warning(f"Order not found: {exc.order_id}")
        content = {"message": str(exc), "error_code": "ORDER_NOT_FOUND", "order_id": exc.order_id}
        return JSONResponse(content=content, status_code=HTTPStatus.NOT_FOUND)

    @app.exception_handler(InvalidQuantity)
    async def invalid_quantity_handler(request, exc: InvalidQuantity):
        logger.warning(f"Invalid quantity: {exc.quantity}")
        content = {"message": str(exc), "error_code": "INVALID_QUANTITY", "quantity": exc.quantity}
        return JSONResponse(content=content, status_code=HTTPStatus.BAD_REQUEST)

    @app.exception_handler(JOIDeliveryException)
    async def joi_delivery_exception_handler(request, exc: JOIDeliveryException):
        logger.error(f"JOI Delivery error: {exc}")
        content = {"message": str(exc), "error_code": "INTERNAL_ERROR"}
        return JSONResponse(content=content, status_code=HTTPStatus.INTERNAL_SERVER_ERROR)

    return app


app = create_app()


def main():
    uvicorn.run(app, host="127.0.0.1", port=8020)


if __name__ == "__main__":
    main()
