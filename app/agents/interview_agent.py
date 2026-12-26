
import json

from groq import Groq
from app.core.config import settings


class InterviewPreparationAgent:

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

    # Generate interview questions
    def generate_questions(
        self,
        target_role: str,
        experience_level: str = "beginner",
        num_questions: int = 5
    ) -> dict:

        if not target_role or not target_role.strip():
            raise ValueError("Target role cannot be empty.")

        if experience_level not in [
            "beginner",
            "intermediate",
            "advanced"
        ]:
            raise ValueError(
                "Invalid experience level."
            )

        if not 1 <= num_questions <= 15:
            raise ValueError(
                "Number of questions must be between 1 and 15."
            )

        client = self.get_client()

        prompt = f"""
You are a professional technical interview preparation assistant.

Generate {num_questions} interview questions for the following role:

Target Role: {target_role}
Experience Level: {experience_level}

Requirements:

1. Generate relevant interview questions.
2. Include technical and practical questions.
3. Match the difficulty with the experience level.
4. Avoid duplicate questions.
5. Keep questions clear and understandable.

Return valid JSON in this format:

{{
    "target_role": "{target_role}",
    "experience_level": "{experience_level}",
    "questions": [
        {{
            "question_number": 1,
            "question": "Explain Python programming.",
            "topic": "Python",
            "difficulty": "beginner"
        }}
    ]
}}
"""

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert technical interview coach. "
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
            temperature=0.4
        )

        response_content = (
            response.choices[0].message.content
        )

        if not response_content:
            raise ValueError(
                "AI returned an empty response."
            )

        result = json.loads(response_content)

        questions = result.get("questions", [])

        if not isinstance(questions, list):
            raise ValueError(
                "Invalid questions returned by AI."
            )

        return {
            "success": True,
            "target_role": target_role,
            "experience_level": experience_level,
            "total_questions": len(questions),
            "questions": questions
        }

    # Evaluate candidate answer
    def evaluate_answer(
        self,
        target_role: str,
        question: str,
        answer: str
    ) -> dict:

        if not target_role.strip():
            raise ValueError("Target role cannot be empty.")

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if not answer.strip():
            raise ValueError("Answer cannot be empty.")

        client = self.get_client()

        prompt = f"""
You are a professional interview evaluator.

Evaluate the candidate's answer.

Target Role:
{target_role}

Interview Question:
{question}

Candidate Answer:
{answer}

Evaluate the answer based on:

1. Relevance to the question.
2. Technical correctness.
3. Clarity of explanation.
4. Completeness.
5. Practical understanding.

Be fair and constructive.

Do not reward an answer simply because it is long.
Do not invent experience or qualifications for the candidate.

Return valid JSON in this format:

{{
    "score": 75,
    "rating": "Good",
    "strengths": [
        "The answer is relevant."
    ],
    "weaknesses": [
        "Some important details are missing."
    ],
    "improvement_suggestions": [
        "Explain the concept with a practical example."
    ],
    "better_answer": "An example of a clearer and more complete answer.",
    "feedback": "Overall evaluation of the answer."
}}
"""

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an experienced technical interviewer. "
                        "Evaluate answers fairly and return valid JSON."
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

        response_content = (
            response.choices[0].message.content
        )

        if not response_content:
            raise ValueError(
                "AI returned an empty evaluation."
            )

        result = json.loads(response_content)

        # Validate score
        try:
            score = int(result.get("score", 0))
            score = max(0, min(100, score))
        except (TypeError, ValueError):
            score = 0

        return {
            "success": True,
            "target_role": target_role,
            "question": question,
            "score": score,
            "rating": result.get("rating", "Not rated"),
            "strengths": result.get("strengths", []),
            "weaknesses": result.get("weaknesses", []),
            "improvement_suggestions": result.get(
                "improvement_suggestions", []
            ),
            "better_answer": result.get("better_answer", ""),
            "feedback": result.get("feedback", "")
        }


# Create Interview Agent object
interview_agent = InterviewPreparationAgent()
