from fastapi import APIRouter

from .controller.cart_controller import router as cart_router
from .controller.inventory_controller import router as inventory_router
from .controller.order_controller import router as order_router
from .controller.review_controller import router as review_router
from .system.routes import router as system_router

router = APIRouter()

router.include_router(cart_router)
router.include_router(inventory_router)
router.include_router(order_router)
router.include_router(review_router)
router.include_router(system_router)
