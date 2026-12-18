import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from supabase import Client, create_client
from fastapi.middleware.cors import CORSMiddleware
# Load credentials before importing app modules that may read env vars
load_dotenv()

from app.routes.auth import router as auth_router
from app.routes.protected import router as protected_router
from app.routes.documents import router as documents_router
from app.routes.invoices import router as invoices_router
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
print("Supabase URL:", repr(SUPABASE_URL))
print("Supabase key loaded:", bool(SUPABASE_KEY))

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase credentials are missing in .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(
    title="BizPilot AI API",
    description="Business Document Intelligence Platform",
    version="1.0.0",
)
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
app.include_router(auth_router)
app.include_router(protected_router)
app.include_router(documents_router)
app.include_router(invoices_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to BizPilot AI!",
        "status": "Backend is running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "BizPilot AI",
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
        records = result.data or []

        return {
            "message": "Supabase connection successful!",
            "database": "Connected",
            "records_found": len(records),
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database connection failed: {str(error)}",
        )