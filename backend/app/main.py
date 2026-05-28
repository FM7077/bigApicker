from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analysis, auth, enhancements, ingest, jobs, market, rankings, sectors, stocks
from app.core.config import settings
from app.core.database import Base, engine
from app.core.security import password_gate
from app.jobs.scheduler import start_scheduler_if_enabled


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)

    app = FastAPI(title=settings.app_name, version="0.1.0")
    scheduler = start_scheduler_if_enabled()
    app.middleware("http")(password_gate)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "environment": settings.environment}

    app.include_router(market.router, prefix="/api/market", tags=["market"])
    app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
    app.include_router(rankings.router, prefix="/api/rankings", tags=["rankings"])
    app.include_router(sectors.router, prefix="/api/sectors", tags=["sectors"])
    app.include_router(stocks.router, prefix="/api/stocks", tags=["stocks"])
    app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])
    app.include_router(ingest.router, prefix="/api/ingest", tags=["ingest"])
    app.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])
    app.include_router(enhancements.router, prefix="/api", tags=["enhancements"])

    static_dir = Path(__file__).resolve().parent.parent / "static"
    assets_dir = static_dir / "_next"
    if assets_dir.exists():
        app.mount("/_next", StaticFiles(directory=assets_dir), name="next-assets")
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

        @app.get("/", include_in_schema=False)
        def index() -> FileResponse:
            return FileResponse(static_dir / "index.html")

        @app.get("/{full_path:path}", include_in_schema=False)
        def frontend_fallback(full_path: str) -> FileResponse:
            if full_path.startswith("api/") or full_path == "health":
                return FileResponse(static_dir / "404.html", status_code=404)
            candidate = static_dir / full_path
            if candidate.is_file():
                return FileResponse(candidate)
            html_candidate = static_dir / f"{full_path}.html"
            if html_candidate.is_file():
                return FileResponse(html_candidate)
            nested_index = static_dir / full_path / "index.html"
            if nested_index.is_file():
                return FileResponse(nested_index)
            return FileResponse(static_dir / "index.html")

    @app.on_event("shutdown")
    def shutdown_scheduler() -> None:
        if scheduler and scheduler.running:
            scheduler.shutdown()

    return app


app = create_app()
