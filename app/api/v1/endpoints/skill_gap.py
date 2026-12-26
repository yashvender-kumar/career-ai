from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/skill-gap",
    tags=["Skill Gap Analysis"],
)


class SkillGapRequest(BaseModel):
    current_skills: List[str] = Field(
        ...,
        min_length=1,
        description="User's existing skills",
    )
    target_role: str = Field(
        ...,
        min_length=2,
        description="Target career role",
    )


class SkillGapResponse(BaseModel):
    success: bool
    target_role: str
    current_skills: List[str]
    missing_skills: List[str]
    recommendations: List[str]


ROLE_ALIASES = {
    "generative ai developer": "genai developer",
    "genai developer": "genai developer",
    "ai agent engineer": "ai agent engineer",
    "ai agents engineer": "ai agent engineer",
    "python developer": "python developer",
    "machine learning engineer": "machine learning engineer",
    "ml engineer": "machine learning engineer",
    "data scientist": "data scientist",
    "backend developer": "backend developer",
}

ROLE_SKILLS = {
    "genai developer": [
        "python",
        "llms",
        "prompt engineering",
        "rag",
        "langchain",
        "vector databases",
        "fastapi",
        "embeddings",
    ],
    "ai agent engineer": [
        "python",
        "llms",
        "langgraph",
        "ai agents",
        "rag",
        "tool calling",
        "prompt engineering",
        "fastapi",
    ],
    "python developer": [
        "python",
        "oop",
        "sql",
        "fastapi",
        "git",
        "rest apis",
    ],
    "machine learning engineer": [
        "python",
        "numpy",
        "pandas",
        "scikit-learn",
        "pytorch",
        "mlops",
        "git",
    ],
    "data scientist": [
        "python",
        "sql",
        "pandas",
        "statistics",
        "machine learning",
        "data visualization",
    ],
    "backend developer": [
        "python",
        "fastapi",
        "sql",
        "rest apis",
        "authentication",
        "docker",
        "git",
    ],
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
    "rest api": "rest apis",
}


def _normalize_skill(skill: str) -> str:
    cleaned = " ".join(skill.strip().lower().split())
    return SKILL_ALIASES.get(cleaned, cleaned)


@router.post("/analyze", response_model=SkillGapResponse)
def analyze_skill_gap(request: SkillGapRequest):
    try:
        normalized_current = [
            _normalize_skill(skill)
            for skill in request.current_skills
            if skill and skill.strip()
        ]
        if not normalized_current:
            raise HTTPException(
                status_code=400,
                detail="Please provide at least one valid skill.",
            )

        target_role = " ".join(request.target_role.strip().split())
        canonical_role = ROLE_ALIASES.get(target_role.lower())
        required_skills = ROLE_SKILLS.get(canonical_role) if canonical_role else None

        if required_skills is None:
            raise HTTPException(
                status_code=404,
                detail="Target role is not supported yet.",
            )

        current_set = set(normalized_current)
        missing_skills = [
            skill for skill in required_skills if skill not in current_set
        ]
        recommendations = [
            f"Start learning {skill}." for skill in missing_skills
        ]

        return SkillGapResponse(
            success=True,
            target_role=target_role,
            current_skills=normalized_current,
            missing_skills=missing_skills,
            recommendations=recommendations,
        )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong during skill gap analysis.",
        )
