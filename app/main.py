from fastapi import FastAPI

from app.api.v1 import router
from app.config.settings import get_settings
from app.middleware.setup import setup_middleware

settings = get_settings()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for eCommerce application",
    version=settings.VERSION,
)
setup_middleware(app)
app.include_router(router)
