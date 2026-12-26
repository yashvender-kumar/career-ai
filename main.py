from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

import app.api.v1.router as v1_router
from app.database.base import Base
from app.database.connection import engine
from app.models import application, user  # noqa: F401

api_router = getattr(v1_router, "router", None) or getattr(v1_router, "api_router", None)
if api_router is None:
    raise RuntimeError("app/api/v1/router.py mein router ya api_router nahi mila")

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Career Intelligence Agent",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000",
        "http://localhost:8000",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/app/", status_code=307)


@app.get("/health", tags=["General"])
def health():
    return {"status": "healthy", "version": "1.0.0"}


@app.exception_handler(Exception)
async def debug_error(request, exc):
    if isinstance(exc, HTTPException):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    return JSONResponse(
        status_code=500,
        content={"error_type": type(exc).__name__, "error": str(exc)[:300]},
    )


BASE_DIR = Path(__file__).resolve().parent
candidate_dirs = [
    BASE_DIR / "frontend",
    BASE_DIR.parent / "frontend",
    BASE_DIR / "app" / "frontend",
]
frontend_dir = next((p for p in candidate_dirs if (p / "index.html").exists()), None)

if frontend_dir is not None:
    app.mount("/app", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")
