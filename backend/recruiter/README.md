
# IntelliGlobe Recruiter Agent

An AI-powered recruiter assistant developed as part of the
IntelliGlobe Verified Talent Platform.

The Recruiter Agent helps recruiters discover candidates,
understand recruitment requirements, and interact with
candidate information through natural language.

## 1. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| AI Agent Framework | LangGraph |
| LLM Provider | Groq / OpenAI |
| Backend Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Driver | Psycopg |
| API Documentation | Swagger / OpenAPI |

## 2. Project Structure

recruiter/
|
|-- app/
|   |
|   |-- agents/
|   |   |-- recruiter_agent.py
|   |
|   |-- api/
|   |   |-- chat.py
|   |
|   |-- core/
|   |   |-- llm.py
|   |
|   |-- data/
|   |   |-- database.py
|   |   |-- candidate_models.py
|   |
|   |-- schemas/
|   |   |-- chat.py
|   |
|   |-- services/
|   |
|   |-- tools/
|   |   |-- candidate_tools.py
|   |
|   |-- main.py
|
|-- tests/
|
|-- .env
|-- .env.example
|-- requirements.txt
|-- README.md

## 3. Current Features

### Recruiter AI Assistant

- Natural language interaction.
- LangGraph-based agent orchestration.
- Groq and OpenAI model configuration.
- Recruitment-related conversational assistance.

### Candidate Discovery

- Search candidates from the existing PostgreSQL database.
- Filter candidates by preferred role.
- Filter candidates by location.
- Filter candidates by notice period.
- Retrieve permitted candidate profile information.

### Database Integration

The Recruiter application reads existing candidate records.

Currently available candidate fields:

- Candidate ID
- Candidate Name
- Preferred Role
- Location
- Notice Period

The current candidate schema does not contain
structured skills, experience, or education fields.

## 4. Environment Configuration

Create a `.env` file in the recruiter directory.

Configure the following variables:

LLM_PROVIDER=groq

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini

DB_HOST=localhost
DB_PORT=5432
DB_NAME=verified_talent_db
DB_USER=postgres
DB_PASSWORD=your_database_password

Never commit `.env` or expose API credentials.

## 5. Installation

Run commands from the backend directory.

Activate the existing virtual environment:

    .\.venv\Scripts\Activate.ps1

Install Recruiter dependencies:

    python -m pip install -r .\recruiter\requirements.txt

## 6. Running the Application

Navigate to the recruiter directory:

    cd .\recruiter

Start the FastAPI application:

    python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001

The Recruiter Agent will run at:

    http://127.0.0.1:8001

Swagger documentation:

    http://127.0.0.1:8001/docs

Health endpoint:

    http://127.0.0.1:8001/health

## 7. API Endpoints

### Health Check

GET /health

Checks whether the Recruiter application is running.

### Recruiter Chat

POST /api/chat

Example request:

{
    "message": "Find candidates whose preferred role contains SAP ABAP"
}

Example request using PowerShell:

    $body = @{
        message = "Find candidates located in Pune"
    } | ConvertTo-Json

    Invoke-RestMethod `
        -Uri "http://127.0.0.1:8001/api/chat" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body

## 8. Agent Architecture

The Recruiter Agent uses a tool-based LangGraph architecture.

Recruiter
    |
    v
FastAPI Chat API
    |
    v
Recruiter Agent
    |
    v
Groq / OpenAI LLM
    |
    v
Candidate Search Tools
    |
    v
PostgreSQL Database
    |
    v
Candidate Search Results
    |
    v
Recruiter Agent Response

## 9. Security and Data Protection

- Candidate information is retrieved from the existing database.
- Candidate document contents are not exposed through search.
- Sensitive candidate information must not be exposed.
- Final hiring decisions remain under human recruiter control.
- Shortlisting must require explicit authorization.
- Employer-level data isolation and recruiter authentication
  must be implemented before production deployment.

## 10. Planned Enhancements

- Recruiter authentication and authorization.
- Employer and recruiter management.
- Job description creation and management.
- Candidate matching and evaluation.
- Explainable candidate match scoring.
- Candidate comparison.
- Shortlisting workflow.
- Recruitment pipeline management.
- Interview scheduling.
- Email notifications.
- Recruitment analytics.

## 11. Development Status

Current implementation:

- Recruiter Agent foundation.
- LLM integration.
- Candidate database connectivity.
- Candidate search tool.
- FastAPI chat endpoint.

This is an initial development MVP.
