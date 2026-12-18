
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from supabase import Client, create_client

# Load environment variables
load_dotenv()

# Import application routes
from app.routes.auth import router as auth_router
from app.routes.protected import router as protected_router
from app.routes.documents import router as documents_router
from app.routes.invoices import router as invoices_router


# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase environment variables are missing")

supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


# FastAPI application
app = FastAPI(
    title="BizPilot AI API",
    description="Business Document Intelligence Platform",
    version="1.0.0",
)


# CORS configuration
FRONTEND_URL = os.getenv("FRONTEND_URL", "").rstrip("/")

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if FRONTEND_URL:
    ALLOWED_ORIGINS.append(FRONTEND_URL)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register routers
app.include_router(auth_router)
app.include_router(protected_router)
app.include_router(documents_router)
app.include_router(invoices_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to BizPilot AI!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "BizPilot AI"
    }


@app.get("/db-test")
def database_test():
    try:
        result = (
            supabase
            .table("documents")
            .select("id")
            .limit(1)
            .execute()
        )

        return {
            "message": "Supabase connection successful!",
            "database": "Connected",
            "records_found": len(result.data or [])
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed"
        )
