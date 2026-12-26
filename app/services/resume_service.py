
from pathlib import Path

from app.agents.resume_agent import resume_agent


class ResumeService:

    def analyze_resume(self, file_path: str) -> dict:
        """
        Process an uploaded resume and analyze it using AI.
        """

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError("Resume file not found.")

        if path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF resumes are supported.")

        try:
            result = resume_agent.process_resume(str(path))

            if not isinstance(result, dict):
                raise ValueError("Invalid response from Resume Agent.")

            if not result.get("success"):
                raise ValueError(
                    result.get("message", "Resume analysis failed.")
                )

            return {
                "success": True,
                "message": "Resume analyzed successfully.",
                "analysis": result.get("analysis", {})
            }

        except Exception:
            raise

    def get_resume_information(self, file_path: str) -> dict:
        """
        Return basic information about an uploaded resume.
        """

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError("Resume file not found.")

        return {
            "filename": path.name,
            "file_extension": path.suffix.lower(),
            "file_size_bytes": path.stat().st_size
        }


# Create Resume Service object
resume_service = ResumeService()
