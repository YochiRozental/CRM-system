import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    auth,
    calendar,
    customers,
    health,
    lead_messages,
    leads,
    meetings,
    organizations,
    parties,
    payments,
    preferences,
    projects,
    properties,
    relationships,
    task_templates,
    tasks,
    timeline,
    users,
)
from app.core.config import get_settings

settings = get_settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("arion")

app = FastAPI(
    title="ARION API",
    description="ARION Office Operating System - MVP backend",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_allow_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(leads.router)
app.include_router(lead_messages.router)
app.include_router(customers.router)
app.include_router(parties.router)
app.include_router(organizations.router)
app.include_router(properties.router)
app.include_router(projects.router)
app.include_router(payments.router)
app.include_router(relationships.router)
app.include_router(tasks.router)
app.include_router(task_templates.router)
app.include_router(timeline.router)
app.include_router(meetings.router)
app.include_router(calendar.router)
app.include_router(preferences.router)
app.include_router(users.router)


@app.get("/")
def root() -> dict:
    return {"name": settings.app_name, "status": "running"}
