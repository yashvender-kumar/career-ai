
import json
from typing import Any

from groq import Groq
from app.core.config import settings


class JobMatchingAgent:

    def __init__(self):
        self.client = None
        self.model = "llama-3.3-70b-versatile"

    def get_client(self) -> Groq:

        if not settings.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. Please configure it in .env"
            )

        if self.client is None:
            self.client = Groq(
                api_key=settings.GROQ_API_KEY
            )

        return self.client

    def match_jobs(
        self,
        current_skills: list[str],
        jobs: list[dict[str, Any]]
    ) -> dict:

        # Validate candidate skills
        clean_skills = [
            skill.strip()
            for skill in current_skills
            if isinstance(skill, str) and skill.strip()
        ]

        if not clean_skills:
            raise ValueError(
                "Candidate skills cannot be empty."
            )

        if not jobs:
            raise ValueError(
                "Job listings cannot be empty."
            )

        # Validate and prepare job listings
        clean_jobs = []

        for index, job in enumerate(jobs):

            if not isinstance(job, dict):
                continue

            required_skills = job.get(
                "required_skills", []
            )

            if not isinstance(required_skills, list):
                required_skills = []

            clean_jobs.append({
                "job_id": str(
                    job.get("job_id", index + 1)
                ),
                "title": str(
                    job.get("title", "Not provided")
                ),
                "company": str(
                    job.get("company", "Not provided")
                ),
                "description": str(
                    job.get("description", "")
                ),
                "required_skills": required_skills
            })

        if not clean_jobs:
            raise ValueError(
                "No valid job listings were provided."
            )

        # Initialize Groq client
        client = self.get_client()

        # Prepare AI prompt
        prompt = f"""
You are a professional AI Job Matching Assistant.

Analyze the candidate skills against the supplied job listings.

Candidate Skills:
{json.dumps(clean_skills)}

Available Job Listings:
{json.dumps(clean_jobs)}

Your tasks:

1. Compare candidate skills with job requirements.
2. Calculate a realistic matching percentage.
3. Identify matched skills.
4. Identify missing skills.
5. Explain why the candidate matches each job.
6. Rank jobs from highest to lowest matching percentage.
7. Only analyze the provided job listings.
8. Never invent jobs or companies.
9. Use the exact job_id supplied in each listing.

Return valid JSON in this format:

{{
    "matches": [
        {{
            "job_id": "1",
            "matching_percentage": 80,
            "matched_skills": ["Python"],
            "missing_skills": ["Docker"],
            "reason": "The candidate has relevant Python experience."
        }}
    ],
    "overall_summary": "Candidate matching summary."
}}
"""

        # Send request to Groq
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional AI job matching agent. "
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
            temperature=0.2
        )

        # Safely read AI response
        response_content = (
            response.choices[0].message.content
        )

        if not response_content:
            raise ValueError(
                "Groq returned an empty response."
            )

        result = json.loads(response_content)

        # Validate returned job IDs
        job_lookup = {
            job["job_id"]: job
            for job in clean_jobs
        }

        final_matches = []

        for match in result.get("matches", []):

            if not isinstance(match, dict):
                continue

            job_id = str(
                match.get("job_id", "")
            )

            if job_id not in job_lookup:
                continue

            # Validate matching percentage
            try:
                percentage = int(
                    match.get("matching_percentage", 0)
                )
                percentage = max(
                    0, min(100, percentage)
                )
            except (TypeError, ValueError):
                percentage = 0

            job = job_lookup[job_id]

            final_matches.append({
                "job_id": job_id,
                "job_title": job["title"],
                "company": job["company"],
                "matching_percentage": percentage,
                "matched_skills": match.get(
                    "matched_skills", []
                ),
                "missing_skills": match.get(
                    "missing_skills", []
                ),
                "reason": match.get(
                    "reason", ""
                )
            })

        # Sort jobs by matching percentage
        final_matches.sort(
            key=lambda item: item["matching_percentage"],
            reverse=True
        )

        return {
            "success": True,
            "total_jobs_analyzed": len(clean_jobs),
            "matches": final_matches,
            "overall_summary": result.get(
                "overall_summary", ""
            )
        }


# Create agent instance
job_matching_agent = JobMatchingAgent()
