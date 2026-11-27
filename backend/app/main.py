from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url="/api/v1/openapi.json"
)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For dev only, update for prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "project": settings.PROJECT_NAME}

# Routers
from app.api.routers import auth, tutor, curriculum, assessment, schedule, student, wellbeing, admin
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(tutor.router, prefix="/api/v1/tutor", tags=["tutor"])
app.include_router(curriculum.router, prefix="/api/v1/curriculum", tags=["curriculum"])
app.include_router(assessment.router, prefix="/api/v1/assessment", tags=["assessment"])
app.include_router(schedule.router, prefix="/api/v1/schedule", tags=["schedule"])
app.include_router(student.router, prefix="/api/v1/student", tags=["student"])
app.include_router(wellbeing.router, prefix="/api/v1/wellbeing", tags=["wellbeing"])
app.include_router(wellbeing.progress_router, prefix="/api/v1/student", tags=["student"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])
