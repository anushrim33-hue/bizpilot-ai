
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.routes.dependencies import get_current_user


router = APIRouter(
    prefix="/invoices",
    tags=["Invoice Management"]
)


class ReviewRequest(BaseModel):
    review_status: Literal["approved", "rejected"]


# 1. Get all invoices belonging to the logged-in user
@router.get("/")
def get_invoices(
    context: dict = Depends(get_current_user)
):
    user = context["user"]
    supabase = context["supabase"]

    try:
        result = (
            supabase.table("invoices")
            .select("*")
            .eq("owner_id", str(user.id))
            .order("created_at", desc=True)
            .execute()
        )

        return {
            "message": "Invoices retrieved successfully.",
            "count": len(result.data or []),
            "invoices": result.data or []
        }

    except Exception as error:
        print("GET INVOICES ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve invoices."
        )


# 2. Get one invoice by ID
@router.get("/{invoice_id}")
def get_invoice(
    invoice_id: str,
    context: dict = Depends(get_current_user)
):
    user = context["user"]
    supabase = context["supabase"]

    try:
        result = (
            supabase.table("invoices")
            .select("*")
            .eq("id", invoice_id)
            .eq("owner_id", str(user.id))
            .limit(1)
            .execute()
        )

        if not result.data:
            raise HTTPException(
                status_code=404,
                detail="Invoice not found."
            )

        return {
            "message": "Invoice retrieved successfully.",
            "invoice": result.data[0]
        }

    except HTTPException:
        raise

    except Exception as error:
        print("GET INVOICE ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve invoice."
        )


# 3. Approve or reject an invoice
@router.patch("/{invoice_id}/review")
def review_invoice(
    invoice_id: str,
    request: ReviewRequest,
    context: dict = Depends(get_current_user)
):
    user = context["user"]
    supabase = context["supabase"]

    try:
        result = (
            supabase.table("invoices")
            .update({
                "review_status": request.review_status
            })
            .eq("id", invoice_id)
            .eq("owner_id", str(user.id))
            .eq("review_status", "pending")
            .execute()
        )

        if not result.data:
            raise HTTPException(
                status_code=404,
                detail="Pending invoice not found."
            )

        return {
            "message": f"Invoice {request.review_status} successfully.",
            "invoice": result.data[0]
        }

    except HTTPException:
        raise

    except Exception as error:
        print("INVOICE REVIEW ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not update invoice review status."
        )
