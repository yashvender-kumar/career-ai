
from app.agents.skill_gap_agent import skill_gap_agent
from app.agents.job_matching_agent import job_matching_agent
from app.agents.interview_agent import interview_agent
from app.agents.career_roadmap_agent import career_roadmap_agent


class CareerService:

    # Skill Gap Analysis
    def analyze_skill_gap(
        self,
        current_skills: list[str],
        target_role: str
    ) -> dict:

        return skill_gap_agent.process_skill_gap(
            current_skills=current_skills,
            target_role=target_role
        )

    # Job Matching
    def match_jobs(
        self,
        current_skills: list[str],
        jobs: list[dict]
    ) -> dict:

        return job_matching_agent.match_jobs(
            current_skills=current_skills,
            jobs=jobs
        )

    # Generate Interview Questions
    def prepare_interview(
        self,
        target_role: str,
        experience_level: str = "beginner",
        num_questions: int = 5
    ) -> dict:

        return interview_agent.generate_questions(
            target_role=target_role,
            experience_level=experience_level,
            num_questions=num_questions
        )

    # Evaluate Interview Answer
    def evaluate_interview_answer(
        self,
        target_role: str,
        question: str,
        answer: str
    ) -> dict:

        return interview_agent.evaluate_answer(
            target_role=target_role,
            question=question,
            answer=answer
        )

    # Generate Career Roadmap
    def generate_career_roadmap(
        self,
        current_skills: list[str],
        target_role: str,
        experience_level: str = "beginner",
        available_hours_per_day: int = 3
    ) -> dict:

        return career_roadmap_agent.generate_roadmap(
            current_skills=current_skills,
            target_role=target_role,
            experience_level=experience_level,
            available_hours_per_day=available_hours_per_day
        )


# Create Career Service object
career_service = CareerService()
