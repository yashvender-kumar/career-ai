from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/career-roadmap",
    tags=["Career Roadmap"]
)


class CareerRoadmapRequest(BaseModel):
    current_skills: List[str] = Field(
        ...,
        min_length=1,
        description="User's current skills"
    )
    target_role: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="User's target career role"
    )
    career_goal: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="Alias for target role from frontend"
    )
    experience_level: str | None = Field(
        default=None,
        description="Current experience level"
    )
    current_level: str | None = Field(
        default=None,
        description="Alias for experience level from frontend"
    )
    daily_learning_time: str | None = None
    target_duration: str | None = None


class RoadmapStage(BaseModel):
    stage: str
    duration: str
    topics: List[str]
    project: str
    goal: str


class CareerRoadmapResponse(BaseModel):
    success: bool
    target_role: str
    experience_level: str
    total_stages: int
    roadmap: List[RoadmapStage]
    daily_learning_time: str | None = None
    target_duration: str | None = None


ROLE_ALIASES = {
    "generative ai developer": "genai developer",
    "genai developer": "genai developer",
    "ai agent engineer": "ai agent engineer",
    "python developer": "python developer",
}

CAREER_ROADMAPS = {
    "genai developer": [
        {
            "stage": "Beginner",
            "duration": "2-3 Weeks",
            "topics": [
                "Python Fundamentals",
                "Object Oriented Programming",
                "REST APIs",
                "Git and GitHub"
            ],
            "project": "Build a Python-based chatbot",
            "goal": "Develop strong Python fundamentals."
        },
        {
            "stage": "Intermediate",
            "duration": "3-4 Weeks",
            "topics": [
                "LLMs",
                "Prompt Engineering",
                "LangChain",
                "Embeddings",
                "Vector Databases",
                "RAG"
            ],
            "project": "Build a PDF-based RAG Assistant",
            "goal": "Understand how to build LLM-powered applications."
        },
        {
            "stage": "Advanced",
            "duration": "4-5 Weeks",
            "topics": [
                "LangGraph",
                "AI Agents",
                "Tool Calling",
                "Multi-Agent Systems",
                "FastAPI Integration"
            ],
            "project": "Build a Multi-Agent AI Career Assistant",
            "goal": "Develop production-oriented GenAI applications."
        }
    ],
    "ai agent engineer": [
        {
            "stage": "Beginner",
            "duration": "2-3 Weeks",
            "topics": [
                "Python",
                "Functions",
                "OOP",
                "APIs",
                "JSON"
            ],
            "project": "Build a Simple AI Chatbot",
            "goal": "Understand Python and API fundamentals."
        },
        {
            "stage": "Intermediate",
            "duration": "3-4 Weeks",
            "topics": [
                "LLMs",
                "Prompt Engineering",
                "LangChain",
                "Tool Calling",
                "RAG"
            ],
            "project": "Build an AI Research Assistant",
            "goal": "Understand LLM integration and tool usage."
        },
        {
            "stage": "Advanced",
            "duration": "4-5 Weeks",
            "topics": [
                "LangGraph",
                "Multi-Agent Architecture",
                "Agent Memory",
                "Workflow Automation",
                "FastAPI"
            ],
            "project": "Build a Multi-Agent Automation System",
            "goal": "Develop advanced AI agent workflows."
        }
    ],
    "python developer": [
        {
            "stage": "Beginner",
            "duration": "2-3 Weeks",
            "topics": [
                "Python Basics",
                "Data Types",
                "Loops",
                "Functions",
                "OOP"
            ],
            "project": "Build a Student Management System",
            "goal": "Understand Python programming."
        },
        {
            "stage": "Intermediate",
            "duration": "3-4 Weeks",
            "topics": [
                "FastAPI",
                "SQL",
                "MySQL",
                "REST APIs",
                "Git"
            ],
            "project": "Build a Task Management API",
            "goal": "Develop backend development skills."
        },
        {
            "stage": "Advanced",
            "duration": "4-5 Weeks",
            "topics": [
                "Authentication",
                "JWT",
                "Docker",
                "Testing",
                "Deployment"
            ],
            "project": "Build and Deploy a Complete Backend Application",
            "goal": "Develop production-ready backend applications."
        }
    ]
}


@router.post("/generate", response_model=CareerRoadmapResponse)
def generate_career_roadmap(request: CareerRoadmapRequest):
    try:
        raw_role = (request.target_role or request.career_goal or "").strip()
        if len(raw_role) < 2:
            raise HTTPException(
                status_code=422,
                detail="target_role or career_goal is required."
            )

        normalized_role_key = " ".join(raw_role.lower().split())
        canonical_role = ROLE_ALIASES.get(normalized_role_key, normalized_role_key)

        raw_level = (request.experience_level or request.current_level or "beginner").strip().lower()
        allowed_levels = ["beginner", "intermediate", "advanced"]
        if raw_level not in allowed_levels:
            raise HTTPException(
                status_code=400,
                detail="Invalid experience level."
            )

        roadmap_data = CAREER_ROADMAPS.get(canonical_role)
        if roadmap_data is None:
            raise HTTPException(
                status_code=404,
                detail="Career roadmap for this role is not available."
            )

        roadmap = [RoadmapStage(**stage) for stage in roadmap_data]

        return CareerRoadmapResponse(
            success=True,
            target_role=raw_role,
            experience_level=raw_level,
            total_stages=len(roadmap),
            roadmap=roadmap,
            daily_learning_time=request.daily_learning_time,
            target_duration=request.target_duration
        )

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while generating career roadmap."
        )
