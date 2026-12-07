from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.api.reports import router as reports_router

app = FastAPI(
    title="Medical Report Summarizer API"
)

app.include_router(auth_router)
app.include_router(reports_router)