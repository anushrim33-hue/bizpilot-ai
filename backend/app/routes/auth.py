
from fastapi import APIRouter, HTTPException
from supabase import create_client
import os
from dotenv import load_dotenv

from app.schemas.auth import SignupRequest, LoginRequest

load_dotenv()

# Connect to Supabase Auth
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# -----------------------------
# USER SIGNUP
# -----------------------------

@router.post("/signup")
def signup(user: SignupRequest):

    try:
        response = supabase.auth.sign_up({
            "email": user.email,
            "password": user.password,
            "options": {
                "data": {
                    "full_name": user.full_name
                }
            }
        })

        if not response.user:
            raise HTTPException(
                status_code=400,
                detail="Signup could not be completed."
            )

        return {
            "message": "Registration successful. Check your email if verification is required.",
            "user_id": str(response.user.id),
            "email_confirmation_required": response.session is None
        }

    except HTTPException:
        raise

    except Exception as error:
     print("SUPABASE SIGNUP ERROR:", repr(error))

    raise HTTPException(
        status_code=400,
        detail="Signup failed. Check the backend terminal for details."
    )


# -----------------------------
# USER LOGIN
# -----------------------------

@router.post("/login")
def login(user: LoginRequest):

    try:
        response = supabase.auth.sign_in_with_password({
            "email": user.email,
            "password": user.password
        })

        if not response.session:
            raise HTTPException(
                status_code=401,
                detail="Login successful but no session was returned."
            )

        return {
            "message": "Login successful",
            "user_id": str(response.user.id),
            "access_token": response.session.access_token,
            "token_type": "bearer"
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )
