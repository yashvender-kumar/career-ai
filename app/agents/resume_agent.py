import json
from pathlib import Path

from groq import Groq
from pypdf import PdfReader

from app.core.config import settings


class ResumeAnalyzerAgent:

    def __init__(self):

        if not settings.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Please configure it in the .env file."
            )

        self.client = Groq(
            api_key=settings.GROQ_API_KEY
        )

        self.model = "openai/gpt-oss-120b"

    # 1. Extract text from PDF
    def extract_text(self, file_path: str) -> str:

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                "Resume file does not exist."
            )

        if path.suffix.lower() != ".pdf":
            raise ValueError(
                "Only PDF resumes are supported."
            )

        reader = PdfReader(str(path))

        extracted_text = []

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                extracted_text.append(page_text)

        resume_text = "\n".join(extracted_text).strip()

        if not resume_text:
            raise ValueError(
                "No readable text found in the PDF. "
                "The resume may be scanned or image-based."
            )

        return resume_text

    # 2. Analyze resume using Groq LLM
    def analyze_resume(self, resume_text: str) -> dict:

        if not resume_text.strip():
            raise ValueError("Resume text cannot be empty.")

        prompt = f"""
        You are an expert AI Resume Analyzer.

        Analyze the following resume carefully.

        Extract the information and return ONLY valid JSON.

        Required JSON structure:

        {{
            "candidate_name": "",
            "email": "",
            "phone": "",
            "education": [],
            "technical_skills": [],
            "soft_skills": [],
            "work_experience": [],
            "projects": [],
            "certifications": [],
            "professional_summary": "",
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": []
        }}

        Important instructions:

        1. Extract only information available in the resume.
        2. Do not invent candidate information.
        3. If information is unavailable, use null or an empty list.
        4. Identify technical and soft skills separately.
        5. Provide practical resume improvement suggestions.
        6. Keep the response structured and professional.

        RESUME CONTENT:

        {resume_text[:30000]}
        """

        response = self.client.chat.completions.create(

            model=self.model,

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional AI Resume "
                        "Analysis Assistant. Return valid JSON only."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,

            response_format={
                "type": "json_object"
            }
        )

        result = response.choices[0].message.content

        if not result:
            raise ValueError(
                "The AI model returned an empty response."
            )

        return json.loads(result)

    # 3. Complelte resume analysis pipeline
    def process_resume(self, file_path: str) -> dict:

        # Extract PDF Text
        resume_text = self.extract_text(file_path)

        # Analyze extracted text
        analysis = self.analyze_resume(resume_text)

        return {
            "success": True,
            "message": "Resume analyzed successfully. ",
            "analysis": analysis
        }

# Create agent instance
resume_agent = ResumeAnalyzerAgent()

