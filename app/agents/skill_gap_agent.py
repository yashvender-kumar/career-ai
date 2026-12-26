import json

from groq import Groq

from app.core.config import settings


class SkillGapAnalyzerAgent:

    def __init__(self):

        if not settings.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Configure it in your .env file."
            )

        self.client = Groq(
            api_key=settings.GROQ_API_KEY
        )

        self.model = "llama-3.3-70b-versatile"

    # 1. Analyze skill gaps using AI
    def analyze_skill_gap(
        self,
        current_skills: list,
        target_role: str
    ) -> dict:

        if not current_skills:
            raise ValueError(
                "At least one current skill is required."
            )

        if not target_role.strip():
            raise ValueError(
                "Target role cannot be empty."
            )

        skills = [
            skill.strip()
            for skill in current_skills
            if skill.strip()
        ]

        if not skills:
            raise ValueError(
                "Please provide valid skills."
            )

        # 2. Create AI prompt
        prompt = f"""
        You are an expert AI Career Skill Gap Analyzer.

        Your task is to analyze a user's existing skills
        against the requirements of their target job role.

        USER INFORMATION:

        Current Skills:
        {json.dumps(skills)}

        Target Job Role:
        {target_role}

        Analyze the user's skills and return ONLY valid JSON.

        Use this exact JSON structure:

        {{
            "target_role": "{target_role}",
            "matched_skills": [],
            "missing_skills": [],
            "additional_skills": [],
            "skill_gap_percentage": 0,
            "priority_skills": [],
            "learning_recommendations": [],
            "career_readiness": "",
            "summary": ""
        }}

        INSTRUCTIONS:

        1. Identify skills relevant to the target role.
        2. Identify important missing technical skills.
        3. Identify additional skills that may benefit the user.
        4. Calculate skill_gap_percentage based on missing
           important skills compared to the total required skills.
        5. Keep the percentage between 0 and 100.
        6. Arrange priority skills from most important to least important.
        7. Provide practical learning recommendations.
        8. Do not assume the user knows skills not provided.
        9. Do not invent work experience or qualifications.
        10. Keep recommendations realistic for the target role.
        """

        # 3. Send request to Groq
        response = self.client.chat.completions.create(

            model=self.model,

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional AI Skill Gap "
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

        # 4. Extract AI response
        result = response.choices[0].message.content

        if not result:
            raise ValueError(
                "AI returned an empty response."
            )

        analysis = json.loads(result)

        # 5. Validate AI response
        required_fields = [
            "target_role",
            "matched_skills",
            "missing_skills",
            "additional_skills",
            "skill_gap_percentage",
            "priority_skills",
            "learning_recommendations",
            "career_readiness",
            "summary"
        ]

        for field in required_fields:

            if field not in analysis:
                raise ValueError(
                    f"Missing field in AI response: {field}"
                )

        percentage = analysis["skill_gap_percentage"]

        if (
            not isinstance(percentage, (int, float))
            or isinstance(percentage, bool)
            or not 0 <= percentage <= 100
        ):
            raise ValueError(
                "AI returned an invalid skill gap percentage."
            )

        return analysis

    # 6. Complete skill gap analysis
    def process_skill_gap(
        self,
        current_skills: list,
        target_role: str
    ) -> dict:

        analysis = self.analyze_skill_gap(
            current_skills=current_skills,
            target_role=target_role
        )

        return {
            "success": True,
            "message": "Skill gap analysis completed successfully.",
            "analysis": analysis
        }


# Create agent instance
skill_gap_agent = SkillGapAnalyzerAgent()