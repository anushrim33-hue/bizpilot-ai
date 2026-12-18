
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File


from app.routes.dependencies import get_current_user
from app.services.invoice_ai_service import extract_invoice_data

from app.services.pdf_service import extract_text_from_pdf
router = APIRouter(
    prefix="/documents",
    tags=["Document Management"]
)

BUCKET_NAME = "invoice-documents"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload", status_code=201)
def upload_document(
    file: UploadFile = File(...),
    context: dict = Depends(get_current_user)
):
    user = context["user"]
    supabase = context["supabase"]

    # 1. Validate filename
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # 2. Read file
    file_bytes = file.file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # 3. Check file size
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size must not exceed 10 MB."
        )

    # 4. Check PDF signature
    if not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    # 5. Generate a safe storage path
    document_id = str(uuid.uuid4())
    storage_path = f"{user.id}/{document_id}.pdf"

    try:
        # 6. Upload PDF to Supabase Storage
        supabase.storage.from_(BUCKET_NAME).upload(
            path=storage_path,
            file=file_bytes,
            file_options={
                "content-type": "application/pdf",
                "upsert": "false"
            }
        )

        # 7. Save document information in PostgreSQL
        result = supabase.table("documents").insert({
            "owner_id": str(user.id),
            "file_name": file.filename,
            "storage_path": storage_path,
            "file_type": "application/pdf",
            "file_size": len(file_bytes),
            "status": "uploaded"
        }).execute()

        return {
            "message": "Document uploaded successfully!",
            "document": result.data[0]
        }

    
    except Exception as error:
       print("DOCUMENT UPLOAD ERROR:", repr(error))

    try:
        supabase.storage.from_(BUCKET_NAME).remove(
            [storage_path]
        )
    except Exception as cleanup_error:
        print("CLEANUP ERROR:", repr(cleanup_error))

    raise HTTPException(
        status_code=500,
        detail="Document upload failed. Check backend terminal."
    )


@router.post("/{document_id}/extract-text")
def extract_document_text(
    document_id: str,
    context: dict = Depends(get_current_user)
):
    user = context["user"]
    supabase = context["supabase"]

    # 1. Find the document belonging to the logged-in user
    try:
        result = (
            supabase.table("documents")
            .select("id, file_name, storage_path")
            .eq("id", document_id)
            .limit(1)
            .execute()
        )

        if not result.data:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        document = result.data[0]

        # 2. Download PDF from private Supabase Storage
        pdf_bytes = supabase.storage.from_(BUCKET_NAME).download(
            document["storage_path"]
        )

        # 3. Extract text using our existing PDF service
        extracted = extract_text_from_pdf(pdf_bytes)

        # 4. Return extracted information
        return {
            "message": "PDF text extracted successfully.",
            "document_id": document["id"],
            "file_name": document["file_name"],
            "total_pages": extracted["total_pages"],
            "total_characters": extracted["total_characters"],
            "text": extracted["text"]
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("DOCUMENT EXTRACTION ERROR:", str(error))
        raise HTTPException(
            status_code=500,
            detail="Could not process the uploaded document."
        )

@router.post("/{document_id}/process")
def process_invoice(
    document_id: str,
    context: dict = Depends(get_current_user)
):
    user = context["user"]
    supabase = context["supabase"]

    try:
        # 1. Find this user's uploaded document
        result = (
            supabase.table("documents")
            .select("id, file_name, storage_path")
            .eq("id", document_id)
            .eq("owner_id", user.id)
            .limit(1)
            .execute()
        )

        if not result.data:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        document = result.data[0]

        # 2. Prevent duplicate invoice processing
        existing = (
            supabase.table("invoices")
            .select("id")
            .eq("document_id", document_id)
            .limit(1)
            .execute()
        )

        if existing.data:
            raise HTTPException(
                status_code=409,
                detail="This document has already been processed."
            )

        # 3. Download PDF from private Supabase Storage
        pdf_bytes = (
            supabase.storage
            .from_("invoice-documents")
            .download(document["storage_path"])
        )

        # 4. Extract PDF text
        pdf_result = extract_text_from_pdf(pdf_bytes)

        # 5. Send extracted text to Gemini
        invoice_data = extract_invoice_data(
            pdf_result["text"]
        )

        # 6. Prepare database record
        invoice_record = {
            "owner_id": user.id,
            "document_id": document["id"],
            "invoice_number": invoice_data.get("invoice_number"),
            "vendor_name": invoice_data.get("supplier_name"),
            "invoice_date": invoice_data.get("invoice_date"),
            "due_date": invoice_data.get("due_date"),
            "subtotal": invoice_data.get("subtotal"),
            "tax_amount": invoice_data.get("tax"),
            "total_amount": invoice_data.get("total_amount"),
            "currency": invoice_data.get("currency") or "INR",
            "extracted_data": invoice_data,
            "review_status": "pending"
        }

        # 7. Save invoice in PostgreSQL
        saved = (
            supabase.table("invoices")
            .insert(invoice_record)
            .execute()
        )

        if not saved.data:
            raise HTTPException(
                status_code=500,
                detail="Invoice could not be saved."
            )

        # 8. Return saved invoice
        return {
            "message": "Invoice processed and saved successfully!",
            "document_id": document_id,
            "invoice": saved.data[0]
        }

    except HTTPException:
        raise

    except Exception as error:
        print("INVOICE PROCESSING ERROR:", str(error))

        if "invoices_document_id_key" in str(error):
            raise HTTPException(
                status_code=409,
                detail="An invoice already exists for this document."
            )

        raise HTTPException(
            status_code=500,
            detail="Invoice processing failed."
        )
