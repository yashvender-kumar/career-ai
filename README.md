# CareerAI — AI Career Intelligence Agent

Full-stack career assistant built with **FastAPI**, **SQLAlchemy (MySQL)**, **Pydantic**, and vanilla **HTML/CSS/JS**, with JWT-authenticated workflows for resume analysis, skill-gap evaluation, job matching, interview prep, dynamic career roadmaps, and application tracking.

## Features

- **Authentication:** JWT-based auth stored client-side with guarded API calls and error toasts.
- **Resume Analyzer:** Upload and analyze resumes against target roles.
- **Skill Gap Analysis:** Identify missing technical skills and focus areas.
- **Job Matching:** Role and skill-based matching endpoints.
- **Interview Prep:** Question generation and answer evaluation workflows.
- **Career Roadmap:** Dynamic multi-phase roadmap generation and rendering.
- **Application Tracker:** Full CRUD persistence in MySQL (`Applied`, `Interview`, `Offer`, `Rejected`) with search and live summary stats.

## Project Structure

```text
AI-Career-Intelligence-Agent/
├── app/
│   ├── api/v1/endpoints/   # FastAPI routers
│   ├── core/               # Auth dependencies & config
│   ├── database/           # DB connection & session setup
│   ├── models/             # SQLAlchemy models (e.g., application.py)
│   ├── schemas/            # Pydantic request/response schemas
│   └── services/           # Business logic (e.g., application_service.py)
├── frontend/
│   ├── css/                # Stylesheets & responsive rules
│   ├── js/                 # api.js, app.js, dashboard.js, navigation.js
│   └── pages/              # applications.html, interview.html, jobs.html, resume.html, roadmap.html, skill-gap.html
├── main.py                 # FastAPI app entry point
└── requirements.txt

Local Setup

1.Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

2.Install dependencies
pip install -r requirements.txt

3.Configure environment variables
Create a .env file in the project root with your MySQL connection string, JWT secret, and LLM/HuggingFace keys (never commit .env).

4.Run the server
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000



