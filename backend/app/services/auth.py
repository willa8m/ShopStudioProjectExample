from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.enums import UserRole, UserStatus
from app.models.user import User
from app.repositories.users import UserRepository
from app.schemas.user import LoginRequest, RegisterRequest


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)

    def register(self, payload: RegisterRequest) -> tuple[User, str, str]:
        if self.users.get_by_email(payload.email):
            raise AppError(
                "VALIDATION_ERROR",
                "Email already exists",
                422,
                {"field": "email"},
            )
        user = User(
            name=payload.name,
            email=payload.email.lower(),
            password_hash=hash_password(payload.password),
            role=UserRole.CUSTOMER,
        )
        self.users.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user, create_access_token(user.id), create_refresh_token(user.id)

    def login(self, payload: LoginRequest) -> tuple[User, str, str]:
        user = self.users.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise AppError("INVALID_CREDENTIALS", "Email or password is invalid", 401)
        if user.status == UserStatus.BLOCKED:
            raise AppError("USER_BLOCKED", "User is blocked", 423)
        return user, create_access_token(user.id), create_refresh_token(user.id)

    def refresh(self, refresh_token: str | None) -> str:
        if not refresh_token:
            raise AppError("UNAUTHORIZED", "Refresh token is missing", 401)
        payload = decode_token(refresh_token, "refresh")
        user = self.users.get(str(payload["sub"]))
        if not user or user.status != UserStatus.ACTIVE:
            raise AppError("UNAUTHORIZED", "Refresh token is invalid", 401)
        return create_access_token(user.id)
