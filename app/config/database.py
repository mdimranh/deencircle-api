from sqlmodel import Session, create_engine

from .settings import get_settings

settings = get_settings()
engine = create_engine(settings.DATABASE_URL, echo=True)


def get_db():
    try:
        db = Session(engine)
        yield db
    finally:
        db.close()
