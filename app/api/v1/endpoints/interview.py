from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List

router = APIRouter(
    prefix="/interview",
    tags=["Interview Preparation"]
)

# Interview Questions Database
INTERVIEW_QUESTIONS ={

    "genai developer": [
        "What is Generative AI?",
        "What are Large Language Model (LLMs)?",
        "Explain Retrieval Augmented Generation (RAG).",
        "What is the difference between Langchain and LangGraph?",
        "What are vector databases?"
    ],
    "ai agent engineer": [
        "What is an AI Agent?",
        "How do AI Agents use tools?",
        "What is the role of LangGraph?",
        "Explain the concept of multi-agent systems.",
        "What is the difference between an AI Agent and an LLM?"
    ],

    "python developer": [
        "What are Python decorators?",
        "Explain Object-Oriented Programming in Python.",
        "What is the difference between a list and a tuple?",
        "What are Python generators?",
        "How does exception handling work in Python?"
    ]   
}

# Start Interview Request
class InterviewStartRequest(BaseModel):

    target_role: str = Field(
        min_length=2,
        max_length=100
    )

# Start Interview Response
class InterviewStartResponse(BaseModel):

    success: bool
    target_role: str
    total_questions: int
    questions: List[str]

# Answer Evaluation Request
class AnswerEvalutionRequest(BaseModel):

    target_role: str = Field(
        min_length=2,
        max_length=100
    )

    question: str = Field(
        min_length=5
    )

    answer: str = Field(
        min_length=10,
        max_length=5000
    )

# Answer Evaluation Response
class AnswerEvaluationResponse(BaseModel):

    success: bool
    score: int
    strengths: List[str]  
    improvements: List[str]
    feedback: str

# Start Mock Interview API
@router.post(
    "/start",
    response_model = InterviewStartResponse
)

def start_interview(request: InterviewStartRequest):

     target_role = request.target_role.strip().lower()

     questions = INTERVIEW_QUESTIONS.get(target_role)

     if questions is None:
         raise HTTPException(
             status_code=404,
             detail="Interview questions for this role are not available."
         )

     return InterviewStartResponse(
         success = True,
         target_role=request.target_role.strip(),
         total_questions=len(questions),
         questions=questions
     )

# Evaluate Interview Answer API
@router.post(
    "/evalute",
    response_model=AnswerEvaluationResponse
)
def evaluate_answer(request: AnswerEvalutionRequest):

    answer = request.answer.strip()

    if len(answer.split()) < 3:
        raise HTTPException(
            status_code=400,
            detail="Please provide a more detailed answer."
        )

    strengths = []
    improvements = []

    score = 0

    # Check answer length
    word_count = len(answer.split())

    if word_count >= 50:
        score += 40
        strengths.append("Your answer has a good level of details.")

    elif word_count >= 25:
        score += 25
        strengths.append("You have provide a reasonable explanation.")

    else:
        score += 10
        improvements.append("Try to explain your answer in more detail.")

    # Check for explanation struture
    explanation_word = [
        "because",
        "thererfore",
        "first",
        "second",
        "finally",
        "which means"
    ]

    if any(word in answer.lower() for word in explanation_word):
        score += 20
        strengths.append("Your answer show some explanation and struture.")

    else:
        improvements.append(
            "Organize your answer and explain why or how something works."
        )

    # Check for practical experience
    practical_words = [
        "project",
        "implemented",
        "developed",
        "built",
        "used"
    ]

    if any(word in answer.lower() for word in practical_words):
        score += 15
        strengths.append("You mentioned practical experience.")

    else:
        improvements.append(
            "Connect your answer with a practical project or experience."
        )

    # Generate feedback
    if score >= 80:
        feedback = "Good attempt! Keep practising to improve further."

    elif score >= 50:
        feedback = "Your answer has potential. Work on adding more detail."

    else:
        feedback = "Try to provide a clearer and more structured answer."

    return AnswerEvaluationResponse(
        success=True,
        score=score,
        strengths=strengths,
        improvements=improvements,
        feedback=feedback
    ) 
