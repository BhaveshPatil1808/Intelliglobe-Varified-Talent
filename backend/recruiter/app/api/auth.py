
import os

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from app.schemas.auth import RegisterRequest, LoginRequest

from app.services.auth_service import (
    register_recruiter,
    login_recruiter,
    refresh_recruiter_session,
    logout_recruiter
)

from app.core.security import get_current_recruiter


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

COOKIE_NAME = "recruiter_refresh_token"

IS_PRODUCTION = os.getenv("APP_ENV", "development").lower() == "production"

COOKIE_SETTINGS = {
    "key": COOKIE_NAME,
    "httponly": True,
    "secure": IS_PRODUCTION,
    "samesite": "lax",
    "path": "/api/auth",
    "max_age": 7 * 24 * 60 * 60
}


def set_refresh_cookie(response: Response, token: str):
    response.set_cookie(
        value=token,
        **COOKIE_SETTINGS
    )


def clear_refresh_cookie(response: Response):
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/api/auth",
        httponly=True,
        secure=IS_PRODUCTION,
        samesite="lax"
    )


def auth_response(result: dict, response: Response):
    set_refresh_cookie(response, result["refresh_token"])

    return {
        key: value
        for key, value in result.items()
        if key != "refresh_token"
    }


@router.post("/register", status_code=201)
def register(request: RegisterRequest, response: Response):
    result = register_recruiter(request)
    return auth_response(result, response)


@router.post("/login")
def login(request: LoginRequest, response: Response):
    result = login_recruiter(request)
    return auth_response(result, response)


@router.post("/refresh")
def refresh(request: Request, response: Response):
    refresh_token = request.cookies.get(COOKIE_NAME)

    try:
        result = refresh_recruiter_session(refresh_token)
        return auth_response(result, response)
    except HTTPException:
        clear_refresh_cookie(response)
        raise


@router.post("/logout")
def logout(request: Request, response: Response):
    refresh_token = request.cookies.get(COOKIE_NAME)

    logout_recruiter(refresh_token)
    clear_refresh_cookie(response)

    return {"message": "Logged out successfully"}


@router.get("/me")
def get_me(
    recruiter: dict = Depends(get_current_recruiter)
):
    return recruiter
