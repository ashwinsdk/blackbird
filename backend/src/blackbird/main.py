"""FastAPI app for BlackBird. Personal, educational, and legitimate research use only."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from blackbird.api.routes import router
from blackbird.core.config import get_settings

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    summary="Local-first compliant web scraping toolkit",
    description=(
        "BlackBird is for personal, educational, and legitimate research use only. "
        "It does not bypass paywalls, CAPTCHAs, or login walls."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/legal", response_class=HTMLResponse)
def legal_notice() -> str:
    return (
        "<h1>BlackBird Legal Notice</h1>"
        "<p>This tool is intended for personal, educational, and legitimate research use only.</p>"
        "<p>Respect robots.txt, terms of service, copyrights, and applicable law.</p>"
    )

frontend_dist = Path(settings.frontend_dist)
if frontend_dist.exists():
    # API routes are registered first; mount static app afterward for low-overhead single-process serving.
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
else:
    @app.get("/")
    def root() -> dict[str, str]:
        return {
            "app": "BlackBird",
            "status": "running",
            "disclaimer": "Personal, educational, and legitimate research use only.",
        }


