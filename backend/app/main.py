from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.config import settings

app = FastAPI(
    title="FinTrack – Personal Finance & Expense Analytics API",
    description="MySQL-first personal finance platform with secure multi-user data isolation and SQL-powered analytics.",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router, prefix=settings.api_prefix)


@app.get("/health", tags=["health"])
def health():
    return {"status":"ok","service":settings.app_name,"database":"MySQL configured; connectivity is checked on data requests"}
