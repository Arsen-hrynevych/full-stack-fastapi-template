from sqlmodel import Session, create_engine, select

from app import crud
from app.core.authorization import UserRole
from app.core.config import settings
from app.models import User, UserCreate

engine = create_engine(str(settings.DATABASE_URL))


def ensure_user(session: Session, *, email: str, password: str, role: UserRole) -> None:
    user = session.exec(select(User).where(User.email == email)).first()
    if not user:
        user_in = UserCreate(
            email=email,
            password=password,
            role=role,
        )
        crud.create_user(session=session, user_create=user_in)


def init_db(session: Session) -> None:
    ensure_user(
        session,
        email=settings.FIRST_SUPERUSER,
        password=settings.FIRST_SUPERUSER_PASSWORD,
        role=UserRole.admin,
    )
    ensure_user(
        session,
        email="manager@example.com",
        password=settings.FIRST_SUPERUSER_PASSWORD,
        role=UserRole.manager,
    )
    ensure_user(
        session,
        email="member@example.com",
        password=settings.FIRST_SUPERUSER_PASSWORD,
        role=UserRole.member,
    )
