
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.jobs import router as jobs_router
from app.api.recruitment import router as recruitment_router
from app.api.dashboard import router as dashboard_router
from app.data.database import engine

from app.data.job_models import JobBase
from app.data.recruiter_models import RecruiterBase
from app.data.workflow_models import WorkflowBase


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create Recruiter application tables only.
    # Candidate application tables are not modified.

    JobBase.metadata.create_all(bind=engine)
    RecruiterBase.metadata.create_all(bind=engine)
    WorkflowBase.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title="IntelliGlobe Recruiter AI Platform",
    version="1.0.0",
    description=(
        "Recruiter authentication, job management, "
        "candidate discovery and recruitment workflow APIs."
    ),
    lifespan=lifespan
)


app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(jobs_router)
app.include_router(dashboard_router)
app.include_router(recruitment_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "service": "IntelliGlobe Recruiter AI Platform",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "recruiter"
    }
