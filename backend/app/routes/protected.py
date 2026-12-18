
from fastapi import APIRouter, Depends, HTTPException

from app.routes.dependencies import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["User Management"]
)


@router.get("/me")
def get_my_profile(
    context: dict = Depends(get_current_user)
):
    user = context["user"]
    supabase = context["supabase"]

    try:
        result = (
            supabase
            .table("profiles")
            .select("*")
            .eq("id", str(user.id))
            .limit(1)
            .execute()
        )

        profile = result.data[0] if result.data else None

        if not profile:
            raise HTTPException(
                status_code=404,
                detail="User profile not found"
            )

        return {
            "message": "Authenticated successfully",
            "user_id": str(user.id),
            "email": user.email,
            "profile": profile
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve user profile"
        )
