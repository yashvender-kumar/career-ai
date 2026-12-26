from fastapi import FastAPI

from app.api.v1.router import api_router
from app.database.base import Base
from app.database.connection import engine
from app.models import user, application

# Tables banao (agar pehle se nahi hain)
Base.metadata.create_all(bind=engine)

# Initialize FastAPI Application
app = FastAPI(
    title="AI Career Intelligence Agent",
    description=(
        "An advanced AI-powered Multi-Agent Career Management System "
        "for resume analysis, skill gap detection, job matching, "
        "interview preparation and career guidance."
    ),
    version="1.0.0"
)

# Include all API routes
app.include_router(api_router, prefix="/api/v1")


# Root Endpoint
@app.get("/", tags=["General"])
async def root():
    return {
        "success": True,
        "message": "Welcome to AI Career Intelligence Agent",
        "status": "Backend is running successfully"
    }


# Health Check Endpoint
@app.get("/health", tags=["General"])
async def health_check():
    return {
        "success": True,
        "status": "healthy",
        "service": "AI Career Intelligence Agent",
        "version": "1.0.0"
    }

# Temporary: error ki wajah dekhne ke liye
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def debug_error(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error_type": type(exc).__name__, "error": str(exc)[:300]}
    )