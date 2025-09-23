from datetime import datetime, timedelta
from random import randint

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session, select

from app.config.database import get_db
from app.core.lib.sms import send_sms
from app.models.session import Device, PhoneVerification, Session
from app.models.user import User
from app.utils.jwt import JwtToken

from ..schemas.auth import (
    AuthResponseSchema,
    DeviceSchema,
    LoginSchema,
    PhoneVerificationSchema,
)

router = APIRouter()


@router.post("/login", tags=["Auth"])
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
        # send_sms_response = await send_sms(
        #     data.phone,
        #     f"Welcome to DeenCircle! Your verification code is {code}. Enter this to finish creating your account.",
        # )

        # if not send_sms_response:
        #     raise HTTPException(
        #         status_code=500, detail="Failed to send SMS verification code"
        #     )

        # print(send_sms_response)

    return {
        "status": "success",
        "detail": "Verification code sent successfully",
    }


@router.get("/resend-otp", tags=["Auth"])
async def resend(data: LoginSchema, db: Session = Depends(get_db)):
    return await login(data, db)


@router.post("/verify-otp", tags=["Auth"], response_model=AuthResponseSchema)
async def verify(data: PhoneVerificationSchema, db: Session = Depends(get_db)):
    response = dict()
    phone_verification = db.query(PhoneVerification).filter_by(phone=data.phone).first()
    if not phone_verification:
        raise HTTPException(status_code=400, detail="Invalid phone number.")
    if phone_verification.verifiedAt:
        raise HTTPException(
            status_code=400,
            detail="Phone number already verified.",
        )
    if phone_verification.expiresAt < datetime.now():
        raise HTTPException(
            status_code=400,
            detail="Verification code expired.",
        )
    if phone_verification.tryCount >= 3:
        raise HTTPException(
            status_code=400,
            detail="Maximum verification attempts reached. Try again later after 24 hours.",
        )
    if phone_verification.code != data.code:
        phone_verification.lastTryAt = datetime.now()
        phone_verification.tryCount += 1
        db.commit()
        raise HTTPException(status_code=400, detail="Invalid verification code.")

    phone_verification.verifiedAt = datetime.now()
    user = db.query(User).filter_by(phone=data.phone).first()

    if not user:
        user = User(phone=data.phone, username=data.phone, isVerified=True)
        db.add(user)
        db.commit()

    session = Session(
        deviceId=data.deviceId,
        token=(
            await JwtToken().generate(
                {
                    "phone": data.phone,
                    "deviceId": data.deviceId,
                    "userId": user.id,
                    "isVerified": True,
                }
            )
        ).token,
        expiresAt=datetime.now() + timedelta(days=1),
        userId=user.id,
    )
    db.add(session)
    db.commit()

    response["user"] = user
    response["session"] = session

    return response


@router.post("/logout", tags=["Auth"])
async def logout(db: Session = Depends(get_db)):
    session = db.get(Session, data.deviceId)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.loggedOutAt = datetime.now()
    db.commit()

    return {"status": "success", "detail": "Session logged out successfully"}


@router.post("/device", tags=["Auth"], description="Register device")
async def device(req: Request, data: DeviceSchema, db: Session = Depends(get_db)):
    if not req.state.user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    device = db.query(Device).filter_by(deviceId=data.deviceId).first()
    if not device:
        device = Device(
            deviceId=data.deviceId,
            firebaseToken=data.firebaseToken,
            userId=req.state.user.id,
        )
        db.add(device)
    else:
        device.firebaseToken = data.firebaseToken
    db.commit()
    return {"status": "success", "detail": "Device registered successfully"}


def require_auth(request: Request):
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=401, detail="Unauthorized")


@router.get("/verify-session", tags=["Auth"])
async def verify_session(
    db: Session = Depends(get_db), dependencies: Depends = Depends(require_auth)
):
    return {"status": "success", "detail": "Session verified successfully"}
