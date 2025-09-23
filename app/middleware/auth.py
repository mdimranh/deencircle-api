from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.config.database import get_db
from app.models.session import Session
from app.models.user import User


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        authToken = request.headers.get("Authorization")
        request.state.user = None
        if not authToken:
            return await call_next(request)

        db = next(get_db())
        session = db.query(Session).filter_by(token=authToken).first()
        if not session:
            return await call_next(request)
        user = db.query(User).filter_by(id=session.userId).first()
        request.state.user = user
        return await call_next(request)
