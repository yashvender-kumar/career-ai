import os
from typing import Any

from app.agents import rag_agent
from app.agents.career_roadmap_agent import career_roadmap_agent
from app.agents.interview_agent import interview_agent
from app.agents.job_matching_agent import job_matching_agent
from app.agents.resume_agent import resume_agent
from app.agents.skill_gap_agent import skill_gap_agent


class MainCareerAgent:

    def __init__(self) -> None:
        self.agent_name = "AI Career Intelligence Main Agent"

    # Analyze candidate resume
    def analyze_resume(self, file_path: str) -> dict:
        result = resume_agent.process_resume(file_path)
        return {
            "success": True,
            "agent": "Resume Analyzer",
            "result": result,
        }

    # Analyze candidate skill gap
    def analyze_skill_gap(
        self,
        current_skills: list[str],
        target_role: str,
    ) -> dict:
        result = skill_gap_agent.process_skill_gap(
            current_skills=current_skills,
            target_role=target_role,
        )
        return {
            "success": True,
            "agent": "Skill Gap Analyzer",
            "result": result,
        }

    # Match candidate with available jobs
    def match_jobs(
        self,
        current_skills: list[str],
        jobs: list[dict[str, Any]],
    ) -> dict:
        result = job_matching_agent.match_jobs(
            current_skills=current_skills,
            jobs=jobs,
        )
        return {
            "success": True,
            "agent": "Job Matching Agent",
            "result": result,
        }

    # Generate interview questions
    def prepare_interview(
        self,
        target_role: str,
        experience_level: str = "beginner",
        num_questions: int = 5,
    ) -> dict:
        result = interview_agent.generate_questions(
            target_role=target_role,
            experience_level=experience_level,
            num_questions=num_questions,
        )
        return {
            "success": True,
            "agent": "Interview Preparation Agent",
            "result": result,
        }

    # Evaluate interview answer
    def evaluate_interview_answer(
        self,
        target_role: str,
        question: str,
        answer: str,
    ) -> dict:
        result = interview_agent.evaluate_answer(
            target_role=target_role,
            question=question,
            answer=answer,
        )
        return {
            "success": True,
            "agent": "Interview Evaluation Agent",
            "result": result,
        }

    # Generate personalized career roadmap
    def generate_career_roadmap(
        self,
        current_skills: list[str],
        target_role: str,
        experience_level: str = "beginner",
        available_hours_per_day: int = 3,
    ) -> dict:
        result = career_roadmap_agent.generate_roadmap(
            current_skills=current_skills,
            target_role=target_role,
            experience_level=experience_level,
            available_hours_per_day=available_hours_per_day,
        )
        return {
            "success": True,
            "agent": "Career Roadmap Agent",
            "result": result,
        }

    # Get available agent information
    def get_agent_status(self) -> dict:
        return {
            "success": True,
            "main_agent": self.agent_name,
            "available_agents": [
                "Resume Analyzer Agent",
                "Skill Gap Analyzer Agent",
                "Job Matching Agent",
                "Interview Preparation Agent",
                "Career Roadmap Agent",
            ],
            "total_agents": 5,
            "status": "configured",
        }

    def _get_rag_context(self, message: str, user_id: int | None) -> str:
        """Safely pull relevant resume chunks from rag_agent."""
        if user_id is None:
            return ""

        for fn_name in (
            "query_documents",
            "search_documents",
            "retrieve_context",
            "get_context",
        ):
            fn = getattr(rag_agent, fn_name, None)
            if callable(fn):
                try:
                    data = fn(message, user_id)
                    if isinstance(data, list):
                        return "\n".join(str(item) for item in data[:5])
                    return str(data or "")
                except Exception:
                    return ""
        return ""

    def _generate_llm_answer(self, message: str, context: str, route: str) -> str:
        """Use Groq if GROQ_API_KEY is set, else Gemini if GEMINI_API_KEY is set, else fallback."""
        prompt = (
            "You are an AI Career Intelligence Agent for a software engineering candidate. "
            f"Selected route: {route}.\n"
            "Use the retrieved resume/knowledge context if relevant. Be concise and practical.\n\n"
            f"Context:\n{context or 'No uploaded resume context found.'}\n\n"
            f"User Question:\n{message}"
        )

        groq_key = os.getenv("GROQ_API_KEY")
        if groq_key:
            try:
                from groq import Groq

                client = Groq(api_key=groq_key)
                resp = client.chat.completions.create(
                    model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                )
                content = resp.choices[0].message.content
                if content:
                    return content.strip()
            except Exception:
                pass

        gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            try:
                from google import genai

                client = genai.Client(api_key=gemini_key)
                resp = client.models.generate_content(
                    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
                    contents=prompt,
                )
                text = getattr(resp, "text", None)
                if isinstance(text, str) and text.strip():
                    return text.strip()

            except Exception:
                pass

        if context:
            return f"Resume context mila:\n{context[:600]}\n\nAapka sawal: {message}"
        return (
            f"LLM API key configure nahi mili ya call fail hua. "
            f"Route: {route} | Message: {message}"
        )

    # Handle free-text chat from assistant endpoint
    def invoke(self, payload: dict[str, Any]) -> dict[str, Any]:
        message = (payload.get("message") or "").strip()
        user_id = payload.get("user_id")

        if not message:
            return {
                "route": "none",
                "answer": "Please apna question likho.",
            }

        msg_lower = message.lower()

        if "status" in msg_lower or "agent" in msg_lower:
            return {
                "route": "status",
                "answer": self.get_agent_status(),
            }

        if "interview" in msg_lower:
            route = "interview_agent"
        elif "roadmap" in msg_lower:
            route = "career_roadmap_agent"
        elif "skill" in msg_lower or "gap" in msg_lower:
            route = "skill_gap_agent"
        elif "job" in msg_lower or "match" in msg_lower:
            route = "job_matching_agent"
        elif "resume" in msg_lower:
            route = "resume_agent"
        else:
            route = "rag_career_assistant"

        context = self._get_rag_context(message, user_id)
        answer = self._generate_llm_answer(message, context, route)
        return {
            "route": route,
            "answer": answer,
        }


# Create Main Career Agent object
main_career_agent = MainCareerAgent()
main_agent = main_career_agent  # assistant.py ke import ke liye
