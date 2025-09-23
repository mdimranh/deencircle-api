from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session, select

from app.api.schemas.notification import NotificationSchema
from app.config.database import get_db
from app.models.session import Device
from app.models.user import User
from app.utils.firebase import FireBase

router = APIRouter()


@router.post("/notification", tags=["Notification"])
async def Notification(data: NotificationSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(id=data.userId).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    fb = FireBase()
    logs = []
    for device in user.devices:
        send = fb.push_notification_to_token(
            device.firebaseToken, data.message, data.title
        )
        logs.append(send)
    return logs
