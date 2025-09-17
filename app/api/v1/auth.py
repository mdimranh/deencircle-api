from datetime import datetime, timedelta
from random import randint

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.config.database import get_db
from app.core.lib.sms import send_sms
from app.models.session import PhoneVerification
from app.models.user import User

from ..schemas.auth import LoginSchema

router = APIRouter()


@router.post("/login")
async def login(data: LoginSchema, db: Session = Depends(get_db)):
    with db as session:
        # Look for an existing phone verification record
        phone_verification = session.execute(
            select(PhoneVerification).where(PhoneVerification.phone == data.phone)
        ).scalar()

        # Always keep the current code in a variable
        code: int

        if not phone_verification:
            # Generate new code if not exists
            code = randint(100000, 999999)
            verification_data = PhoneVerification(
                phone=data.phone,
                deviceId=data.deviceId,
                code=code,
                expiresAt=datetime.now() + timedelta(hours=2),
            )
            session.add(verification_data)
            session.commit()
        else:
            if phone_verification.expiresAt < datetime.now():
                # Expired → generate a new code
                code = randint(100000, 999999)
                phone_verification.code = code
                phone_verification.expiresAt = datetime.now() + timedelta(hours=2)
                session.commit()
            else:
                # Still valid → reuse existing code
                code = phone_verification.code
                phone_verification.expiresAt = datetime.now() + timedelta(hours=2)
                session.commit()

        # Send SMS with the code
        send_sms_response = await send_sms(
            data.phone,
            f"Welcome to DeenCircle! Your verification code is {code}. Enter this to finish creating your account.",
        )

        if not send_sms_response:
            raise HTTPException(
                status_code=500, detail="Failed to send SMS verification code"
            )

        print(send_sms_response)

    return {
        "status": "success",
        "message": "Verification code sent successfully",
        # ⚠️ For development/testing you can add: "code": code
        # but remove it in production for security
    }
