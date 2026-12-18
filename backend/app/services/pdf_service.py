
from io import BytesIO
from pypdf import PdfReader


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    """
    Extract readable text from a PDF file.
    """

    if not file_bytes:
        raise ValueError("PDF file is empty.")

    try:
        pdf = PdfReader(BytesIO(file_bytes))

        if pdf.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")

        if len(pdf.pages) > 50:
            raise ValueError("PDF cannot contain more than 50 pages.")

        extracted_pages = []

        for page_number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""

            extracted_pages.append({
                "page": page_number,
                "text": text.strip()
            })

        full_text = "\n\n".join(
            page["text"] for page in extracted_pages
            if page["text"]
        )

        if not full_text.strip():
            raise ValueError(
                "No readable text found. This PDF may be scanned."
            )

        return {
            "total_pages": len(pdf.pages),
            "total_characters": len(full_text),
            "text": full_text,
            "pages": extracted_pages
        }

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"Could not read PDF: {str(error)}"
        )
