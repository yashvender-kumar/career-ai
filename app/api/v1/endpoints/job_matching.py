from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/job-matching", tags=["Job Matching"])


class JobMatchingRequest(BaseModel):
    target_role: str = Field(..., min_length=2)
    skills: list[str] = Field(..., min_length=1)
    preferred_location: str | None = None
    experience_level: str | None = None


class JobMatchingResponse(BaseModel):
    success: bool
    job_title: str
    matching_percentage: float
    matched_skills: list[str]
    missing_skills: list[str]
    recommendation: str
    location: str | None = None
    experience_level: str | None = None


ROLE_ALIASES = {
    "generative ai developer": "genai developer",
    "genai developer": "genai developer",
    "ai agent engineer": "ai agent engineer",
    "python developer": "python developer",
}

SKILL_ALIASES = {
    "generative ai": "genai",
    "large language models (llms)": "llms",
    "large language models": "llms",
    "llm": "llms",
    "retrieval-augmented generation (rag)": "rag",
    "retrieval-augmented generation": "rag",
    "vector embeddings": "embeddings",
    "vector database": "vector databases",
    "langraph": "langgraph",
    "oops": "oop",
    "rest apis": "rest api",
}

JOB_DATABASE = {
    "genai developer": {
        "job_title": "Junior GenAI Developer",
        "required_skills": [
            "python", "llms", "rag", "langchain", "prompt engineering",
            "vector databases", "fastapi", "embeddings"
        ],
    },
    "ai agent engineer": {
        "job_title": "Junior AI Agent Engineer",
        "required_skills": [
            "python", "llms", "rag", "langchain", "ai agents",
            "tool calling", "prompt engineering", "fastapi"
        ],
    },
    "python developer": {
        "job_title": "Junior Python Developer",
        "required_skills": [
            "python", "oop", "sql", "fastapi", "git", "rest api"
        ],
    },
}


def _normalize_skill(skill: str) -> str:
    cleaned = " ".join(skill.strip().lower().split())
    return SKILL_ALIASES.get(cleaned, cleaned)


@router.post("/match", response_model=JobMatchingResponse)
def match_jobs(request: JobMatchingRequest):
    current_skills = {
        _normalize_skill(skill)
        for skill in request.skills
        if skill and skill.strip()
    }

    if not current_skills:
        raise HTTPException(status_code=400, detail="Please provide valid skills.")

    raw_role = " ".join(request.target_role.strip().lower().split())
    canonical_role = ROLE_ALIASES.get(raw_role, raw_role)
    job = JOB_DATABASE.get(canonical_role)

    if job is None:
        raise HTTPException(status_code=404, detail="No matching job role found.")

    required_skills = set(job["required_skills"])
    matched_skills = sorted(current_skills & required_skills)
    missing_skills = sorted(required_skills - current_skills)

    matching_percentage = round(
        len(matched_skills) / len(required_skills) * 100, 2
    )

    if matching_percentage >= 80:
        recommendation = "Great match! You can consider applying."
    elif matching_percentage >= 50:
        recommendation = "Good start! Improve your missing skills."
    else:
        recommendation = "Focus on learning the required skills first."

    return JobMatchingResponse(
        success=True,
        job_title=job["job_title"],
        matching_percentage=matching_percentage,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        recommendation=recommendation,
        location=request.preferred_location,
        experience_level=request.experience_level,
    )
