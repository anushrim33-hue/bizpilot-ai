
import os

from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client
from supabase.client import ClientOptions

load_dotenv()

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        # Create a user-scoped Supabase client.
        # The JWT is sent to BOTH Postgres and Storage.
        supabase = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_KEY"),
            options=ClientOptions(
                headers={
                    "Authorization": f"Bearer {token}"
                }
            )
        )

        # Verify the user's JWT with Supabase Auth
        response = supabase.auth.get_user(token)

        if not response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

        return {
            "user": response.user,
            "supabase": supabase
        }

    except HTTPException:
        raise

    except Exception as error:
        print("AUTHENTICATION ERROR:", repr(error))

        raise HTTPException(
            status_code=401,
            detail="Authentication failed. Please log in again."
        )
