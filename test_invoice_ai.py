
import os
import pdfplumber
import pytesseract
from dotenv import load_dotenv
from google import genai

# Load Gemini API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

pdf_path = "uploads/sample_invoice_ocr_test.pdf"

if not api_key:
    print("ERROR: Gemini API key not found.")

elif not os.path.exists(pdf_path):
    print("ERROR: Invoice PDF not found.")

else:
    try:
        # Step 1: Connect to Gemini
        client = genai.Client(api_key=api_key)

        # Step 2: Extract invoice text using OCR
        invoice_text = ""

        with pdfplumber.open(pdf_path) as pdf:

            for page_number, page in enumerate(pdf.pages, start=1):

                print(f"Processing page {page_number}...")

                image = page.to_image(
                    resolution=300
                ).original

                extracted_text = pytesseract.image_to_string(image)

                invoice_text += extracted_text + "\n"

        if not invoice_text.strip():
            print("ERROR: No invoice text extracted.")

        else:
            print("OCR extraction completed!")

            # Step 3: Send invoice text to Gemini
            prompt = f"""
            Extract the following invoice information.

            Return ONLY valid JSON.

            Extract:
            - Seller details
            - Buyer details
            - Invoice number
            - Invoice date
            - Due date
            - GSTIN
            - Line items with description, quantity,
              rate and amount
            - Subtotal
            - CGST
            - SGST
            - Grand total

            Invoice text:

            {invoice_text}
            """

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            print("\n--- GEMINI AI EXTRACTION RESULT ---")
            print(response.text)

    except Exception as error:
        print("ERROR:", error)
