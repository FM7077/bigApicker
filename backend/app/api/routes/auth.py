from fastapi import APIRouter, Response
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter()


class LoginRequest(BaseModel):
    password: str


@router.post("/login")
def login(payload: LoginRequest, response: Response) -> dict:
    if not settings.app_password:
        response.set_cookie("bigapicker_auth", "", httponly=False, samesite="lax")
        return {"authenticated": True, "message": "Password protection is disabled"}
    if payload.password != settings.app_password:
        return {"authenticated": False, "message": "Invalid password"}
    response.set_cookie("bigapicker_auth", payload.password, httponly=False, samesite="lax")
    return {"authenticated": True, "message": "Authenticated"}


@router.post("/logout")
def logout(response: Response) -> dict:
    response.delete_cookie("bigapicker_auth")
    return {"authenticated": False}


@router.get("/status")
def status() -> dict:
    return {"enabled": bool(settings.app_password)}
