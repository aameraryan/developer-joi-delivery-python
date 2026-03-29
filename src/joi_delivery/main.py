from http import HTTPStatus

import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.docs import get_redoc_html
from loguru import logger
from starlette.responses import JSONResponse

from joi_delivery.db.models import Base
from joi_delivery.db.seed import seed_database_if_empty
from joi_delivery.router import router
from joi_delivery.db.session import SessionLocal, engine


def create_app() -> FastAPI:
    app = FastAPI(
        title="JOI Delivery",
        description="A thoughtful, technology-first food and grocery delivery platform",
        version="0.1.0",
        redoc_url=None,
    )

    app.include_router(router)

    # Create tables + seed initial data once.
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_database_if_empty(db)
    logger.info("Database initialized (schema created + seed if empty)")

    @app.exception_handler(RequestValidationError)
    async def custom_validation_exception_handler(request, e):
        exc_str = f"{e}".replace("\n", " ").replace("   ", " ")
        logger.warning(f"{request}: {exc_str}")
        content = {"message": exc_str, "data": None}
        return JSONResponse(content=content, status_code=HTTPStatus.UNPROCESSABLE_ENTITY)

    return app


app = create_app()


@app.get("/redoc", include_in_schema=False)
def custom_redoc():
    return get_redoc_html(
        openapi_url=app.openapi_url,
        title="API Docs",
        redoc_js_url="https://cdn.jsdelivr.net/npm/redoc@2.1.3/bundles/redoc.standalone.js"
    )


def main():
    uvicorn.run(app, host="127.0.0.1", port=8020)


if __name__ == "__main__":
    main()
