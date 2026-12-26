
import json

from groq import Groq
from app.core.config import settings


class CareerRoadmapAgent:

    def __init__(self):
        self.client = None
        self.model = "llama-3.3-70b-versatile"

    # Initialize Groq client
    def get_client(self):

        if not settings.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. Please configure it in .env"
            )

        if self.client is None:
            self.client = Groq(
                api_key=settings.GROQ_API_KEY
            )

        return self.client

    # Generate personalized career roadmap
    def generate_roadmap(
        self,
        current_skills: list[str],
        target_role: str,
        experience_level: str = "beginner",
        available_hours_per_day: int = 3
    ) -> dict:

        # Validate current skills
        clean_skills = [
            skill.strip()
            for skill in current_skills
            if isinstance(skill, str) and skill.strip()
        ]

        if not clean_skills:
            raise ValueError(
                "Current skills cannot be empty."
            )

        # Validate target role
        if not target_role or not target_role.strip():
            raise ValueError(
                "Target role cannot be empty."
            )

        # Validate experience level
        allowed_levels = [
            "beginner",
            "intermediate",
            "advanced"
        ]

        if experience_level not in allowed_levels:
            raise ValueError(
                "Invalid experience level."
            )

        # Validate daily study hours
        if not 1 <= available_hours_per_day <= 12:
            raise ValueError(
                "Available hours must be between 1 and 12."
            )

        # Initialize Groq client
        client = self.get_client()

        # Prepare AI prompt
        prompt = f"""
You are an expert AI Career Roadmap Planner.

Create a personalized learning roadmap for the candidate.

Candidate Current Skills:
{json.dumps(clean_skills)}

Target Career Role:
{target_role}

Experience Level:
{experience_level}

Available Study Time:
{available_hours_per_day} hours per day.

Your responsibilities:

1. Analyze the candidate's current skills.
2. Identify important missing skills.
3. Create a step-by-step career roadmap.
4. Divide the roadmap into beginner, intermediate and advanced stages.
5. Suggest practical projects for each stage.
6. Include learning goals and important topics.
7. Suggest realistic estimated durations.
8. Prioritize skills relevant to the target role.
9. Avoid unnecessary technologies.
10. Make the roadmap practical and achievable.

Return valid JSON in the following format:

{{
    "target_role": "{target_role}",
    "current_level": "{experience_level}",
    "overall_summary": "Career roadmap summary.",
    "total_estimated_duration": "6 months",
    "stages": [
        {{
            "stage": "Beginner",
            "duration": "2 months",
            "learning_goals": [
                "Understand Python fundamentals"
            ],
            "skills_to_learn": [
                "Python",
                "SQL"
            ],
            "projects": [
                "Build a Python application"
            ],
            "milestones": [
                "Complete a Python project"
            ]
        }}
    ],
    "recommended_resources": [
        "Official Python documentation"
    ],
    "final_recommendations": [
        "Build practical projects"
    ]
}}
"""

        # Send request to Groq AI
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional AI career planning assistant. "
                        "Return only valid JSON."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={
                "type": "json_object"
            },
            temperature=0.3
        )

        # Read AI response safely
        response_content = (
            response.choices[0].message.content
        )

        if not response_content:
            raise ValueError(
                "AI returned an empty roadmap."
            )

        # Convert JSON response into Python dictionary
        result = json.loads(response_content)

        # Validate roadmap stages
        stages = result.get("stages", [])

        if not isinstance(stages, list) or not stages:
            raise ValueError(
                "AI did not generate valid roadmap stages."
            )

        # Prepare final response
        return {
            "success": True,
            "target_role": target_role,
            "experience_level": experience_level,
            "current_skills": clean_skills,
            "available_hours_per_day": available_hours_per_day,
            "overall_summary": result.get(
                "overall_summary", ""
            ),
            "total_estimated_duration": result.get(
                "total_estimated_duration", "Not specified"
            ),
            "stages": stages,
            "recommended_resources": result.get(
                "recommended_resources", []
            ),
            "final_recommendations": result.get(
                "final_recommendations", []
            )
        }


# Create Career Roadmap Agent object
career_roadmap_agent = CareerRoadmapAgent()
