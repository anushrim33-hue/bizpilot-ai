
import sys

from app.services.pdf_service import extract_text_from_pdf


if len(sys.argv) < 2:
    print("Usage: py test_pdf.py path_to_pdf")
    raise SystemExit(1)

pdf_path = sys.argv[1]

try:
    with open(pdf_path, "rb") as file:
        pdf_bytes = file.read()

    result = extract_text_from_pdf(pdf_bytes)

    print("\nPDF EXTRACTION SUCCESSFUL!")
    print("Pages:", result["total_pages"])
    print("Characters:", result["total_characters"])

    print("\nEXTRACTED TEXT:")
    print(result["text"][:3000])

except Exception as error:
    print("\nPDF EXTRACTION FAILED:")
    print(error)
