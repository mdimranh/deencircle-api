from fastapi import APIRouter

from . import auth, notification

router = APIRouter()

router.include_router(auth.router)
router.include_router(notification.router)
