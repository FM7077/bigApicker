from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.core.config import settings

PUBLIC_PREFIXES = (
    "/api/auth",
    "/api/ingest",
    "/docs",
    "/openapi.json",
    "/health",
    "/_next",
    "/static",
    "/login",
)


async def password_gate(request: Request, call_next):
    if not settings.app_password:
        return await call_next(request)
    if request.method == "OPTIONS":
        return await call_next(request)
    if request.url.path.startswith(PUBLIC_PREFIXES):
        return await call_next(request)

    header = request.headers.get("x-app-password")
    cookie = request.cookies.get("bigapicker_auth")
    if header == settings.app_password or cookie == settings.app_password:
        return await call_next(request)
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": "Authentication required"}, status_code=401)
    return RedirectResponse("/login")
