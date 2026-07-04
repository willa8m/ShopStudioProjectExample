from typing import Annotated

from fastapi import APIRouter, Cookie, Response, status

from app.api.deps import CurrentUser, DbSession
from app.core.config import get_settings
from app.core.responses import envelope
from app.schemas.user import LoginRequest, RegisterRequest, UserRead
from app.services.auth import AuthService

router = APIRouter()


def set_refresh_cookie(response: Response, refresh_token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        settings.refresh_cookie_name,
        refresh_token,
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        httponly=True,
        secure=settings.environment == "production",
        samesite="lax",
        path="/",
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, response: Response, db: DbSession) -> dict:
    user, access_token, refresh_token = AuthService(db).register(payload)
    set_refresh_cookie(response, refresh_token)
    return envelope({"user": UserRead.model_validate(user), "accessToken": access_token})


@router.post("/login")
def login(payload: LoginRequest, response: Response, db: DbSession) -> dict:
    user, access_token, refresh_token = AuthService(db).login(payload)
    set_refresh_cookie(response, refresh_token)
    return envelope({"user": UserRead.model_validate(user), "accessToken": access_token})


@router.post("/refresh")
def refresh(
    db: DbSession,
    refreshToken: Annotated[str | None, Cookie(alias="refreshToken")] = None,
) -> dict:
    access_token = AuthService(db).refresh(refreshToken)
    return envelope({"accessToken": access_token})


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> Response:
    response.delete_cookie(get_settings().refresh_cookie_name, path="/")
    return response


@router.get("/me")
def me(user: CurrentUser) -> dict:
    return envelope(UserRead.model_validate(user))
