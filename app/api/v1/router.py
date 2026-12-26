from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth, resume, skill_gap, job_matching,
    interview, career_roadmap, application, assistant
)


# Main API Router
api_router = APIRouter()

# Include Routers
api_router.include_router(auth.router)
api_router.include_router(resume.router)
api_router.include_router(skill_gap.router)
api_router.include_router(job_matching.router)
api_router.include_router(interview.router)
api_router.include_router(career_roadmap.router)
api_router.include_router(application.router)
api_router.include_router(assistant.router)


# General API Endpoints
@api_router.get("/", tags=["General"])
async def api_root():
    return {
        "message": "AI Career Intelligence Agent API",
        "version": "1.0.0",
        "status": "active"
    }


@api_router.get("/health", tags=["General"])
async def api_health():
    return {
        "status": "healthy",
        "message": "API router is working successfully"
    }