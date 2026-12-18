
from app.services.pdf_service import extract_text_from_pdf
from app.services.invoice_ai_service import extract_invoice_data

# Change this if your PDF has a different location
PDF_PATH = "sample_invoice_bizpilot.pdf"

try:
    # 1. Read PDF
    with open(PDF_PATH, "rb") as file:
        pdf_bytes = file.read()

    # 2. Extract PDF text
    pdf_result = extract_text_from_pdf(pdf_bytes)

    print("\nPDF TEXT EXTRACTED SUCCESSFULLY!")

    # 3. Send text to Gemini
    invoice_data = extract_invoice_data(pdf_result["text"])

    # 4. Display structured invoice data
    print("\nGEMINI INVOICE EXTRACTION SUCCESSFUL!")
    print("\nSTRUCTURED INVOICE DATA:\n")

    import json
    print(json.dumps(invoice_data, indent=4))

except Exception as error:
    print("\nINVOICE AI TEST FAILED:")
    print(error)
