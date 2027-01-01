
import pdfplumber
import pytesseract
import os

# Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

pdf_path = "uploads/sample_invoice_ocr_test.pdf"

if not os.path.exists(pdf_path):
    print("ERROR: Invoice PDF not found.")

else:
    print("Invoice PDF found!")

    with pdfplumber.open(pdf_path) as pdf:

        print("Total pages:", len(pdf.pages))

        for page_number, page in enumerate(pdf.pages, start=1):

            print(f"\n--- OCR Page {page_number} ---")

            image = page.to_image(resolution=300).original

            extracted_text = pytesseract.image_to_string(image)

            if extracted_text.strip():
                print(extracted_text)
            else:
                print("OCR could not detect any text.")
