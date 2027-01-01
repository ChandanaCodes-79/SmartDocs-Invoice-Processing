
import os
import json
import re

import pdfplumber
import pytesseract

from PIL import Image
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from google import genai


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

load_dotenv()

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Tesseract OCR installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# ==========================================
# 2. CHECK ALLOWED FILE TYPES
# ==========================================

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# ==========================================
# 3. EXTRACT TEXT USING OCR
# ==========================================

def extract_invoice_text(file_path):

    invoice_text = ""

    extension = file_path.rsplit(".", 1)[-1].lower()

    if extension == "pdf":

        with pdfplumber.open(file_path) as pdf:

            for page_number, page in enumerate(pdf.pages, start=1):

                print(f"Processing page {page_number}...")

                image = page.to_image(
                    resolution=300
                ).original

                extracted_text = pytesseract.image_to_string(
                    image
                )

                invoice_text += extracted_text + "\n"

    else:

        image = Image.open(file_path)

        invoice_text = pytesseract.image_to_string(image)

    return invoice_text


# ==========================================
# 4. EXTRACT INVOICE DETAILS USING GEMINI
# ==========================================

def extract_invoice_details(invoice_text):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:

        raise Exception("Gemini API key not found in .env")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an invoice information extraction system.

    Extract invoice information from the supplied OCR text.

    Return ONLY valid JSON.
    Do not include markdown formatting.

    Required JSON structure:

    {{
        "seller_details": {{
            "name": null,
            "address": null,
            "email": null
        }},
        "buyer_details": {{
            "name": null,
            "address": null,
            "gstin": null
        }},
        "invoice_number": null,
        "invoice_date": null,
        "due_date": null,
        "gstin": null,
        "line_items": [
            {{
                "description": null,
                "quantity": null,
                "rate": null,
                "amount": null
            }}
        ],
        "subtotal": null,
        "cgst": null,
        "sgst": null,
        "grand_total": null
    }}

    Rules:
    - Do not invent information.
    - Use null for unavailable values.
    - Extract all available line items.
    - Return numeric values as numbers.
    - Preserve invoice dates as printed.
    - Extract values accurately from the OCR text.

    OCR TEXT:

    {invoice_text}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:

        raise Exception("Gemini returned an empty response.")

    result = response.text.strip()

    # Remove markdown JSON formatting if present

    result = re.sub(
        r"^```(?:json)?\s*",
        "",
        result,
        flags=re.IGNORECASE
    )

    result = re.sub(
        r"\s*```$",
        "",
        result
    )

    invoice_details = json.loads(result)

    if not isinstance(invoice_details, dict):

        raise Exception("Invalid invoice JSON structure.")

    return invoice_details


# ==========================================
# 5. VALIDATE INVOICE DETAILS
# ==========================================


def validate_invoice(invoice):

    issues = []

    seller = invoice.get("seller_details") or {}
    buyer = invoice.get("buyer_details") or {}

    # Check mandatory fields
    required_fields = {
        "Seller Name": seller.get("name"),
        "Buyer Name": buyer.get("name"),
        "Invoice Number": invoice.get("invoice_number"),
        "Invoice Date": invoice.get("invoice_date"),
        "Subtotal": invoice.get("subtotal"),
        "Grand Total": invoice.get("grand_total")
    }

    for field, value in required_fields.items():

        if value is None or str(value).strip() == "":
            issues.append(f"Missing {field}")

    # Validate line items
    line_items = invoice.get("line_items") or []

    if not line_items:

        issues.append("No line items found.")

    else:

        calculated_subtotal = 0

        for index, item in enumerate(line_items, start=1):

            description = item.get("description")
            quantity = item.get("quantity")
            rate = item.get("rate")
            amount = item.get("amount")

            if not description:
                issues.append(
                    f"Line item {index}: Missing description."
                )

            if quantity is None:
                issues.append(
                    f"Line item {index}: Missing quantity."
                )

            if rate is None:
                issues.append(
                    f"Line item {index}: Missing rate."
                )

            if amount is None:
                issues.append(
                    f"Line item {index}: Missing amount."
                )

            # Check amount only when quantity and rate exist
            try:

                if (
                    quantity is not None
                    and rate is not None
                    and amount is not None
                ):

                    expected_amount = (
                        float(quantity) * float(rate)
                    )

                    if abs(expected_amount - float(amount)) > 0.01:

                        issues.append(
                            f"Line item {index}: Amount does not match quantity multiplied by rate."
                        )

            except (ValueError, TypeError):

                issues.append(
                    f"Line item {index}: Invalid numeric values."
                )

            # Include every available amount in subtotal
            if amount is not None:

                try:
                    calculated_subtotal += float(amount)

                except (ValueError, TypeError):

                    issues.append(
                        f"Line item {index}: Invalid amount."
                    )

        # Check subtotal
        subtotal = invoice.get("subtotal")

        try:

            if subtotal is not None:

                if abs(
                    calculated_subtotal - float(subtotal)
                ) > 0.01:

                    issues.append(
                        "Subtotal does not match line item amounts."
                    )

        except (ValueError, TypeError):

            issues.append("Invalid subtotal value.")

    # Check grand total
    try:

        subtotal = invoice.get("subtotal")
        cgst = invoice.get("cgst")
        sgst = invoice.get("sgst")
        grand_total = invoice.get("grand_total")

        if all(
            value is not None
            for value in [subtotal, cgst, sgst, grand_total]
        ):

            expected_total = (
                float(subtotal)
                + float(cgst)
                + float(sgst)
            )

            if abs(expected_total - float(grand_total)) > 0.01:

                issues.append(
                    "Grand total does not match subtotal plus taxes."
                )

    except (ValueError, TypeError):

        issues.append("Invalid invoice summary values.")

    return issues


    # Check mandatory fields

    for field, value in required_fields.items():

        if value is None or str(value).strip() == "":

            issues.append(f"Missing {field}")

    # Check line items

    line_items = invoice.get("line_items") or []

    if not line_items:

        issues.append("No line items found.")

    else:

        calculated_subtotal = 0

        for index, item in enumerate(line_items, start=1):

            description = item.get("description")

            quantity = item.get("quantity")

            rate = item.get("rate")

            amount = item.get("amount")

            if not description:

                issues.append(
                    f"Line item {index}: Missing description."
                )

            if quantity is None:

                issues.append(
                    f"Line item {index}: Missing quantity."
                )

            if rate is None:

                issues.append(
                    f"Line item {index}: Missing rate."
                )

            if amount is None:

                issues.append(
                    f"Line item {index}: Missing amount."
                )

            try:

                if (
                    quantity is not None
                    and rate is not None
                    and amount is not None
                ):

                    expected_amount = float(quantity) * float(rate)

                    if abs(expected_amount - float(amount)) > 0.01:

                        issues.append(
                            f"Line item {index}: Amount does not match quantity multiplied by rate."
                        )

                    calculated_subtotal += float(amount)

            except (ValueError, TypeError):

                issues.append(
                    f"Line item {index}: Invalid numeric values."
                )

        # Compare subtotal against line item amounts

        subtotal = invoice.get("subtotal")

        try:

            if subtotal is not None:

                if abs(
                    calculated_subtotal - float(subtotal)
                ) > 0.01:

                    issues.append(
                        "Subtotal does not match line item amounts."
                    )

        except (ValueError, TypeError):

            issues.append("Invalid subtotal value.")

    # Check grand total calculation

    try:

        subtotal = invoice.get("subtotal")
        cgst = invoice.get("cgst")
        sgst = invoice.get("sgst")
        grand_total = invoice.get("grand_total")

        if all(
            value is not None
            for value in [subtotal, cgst, sgst, grand_total]
        ):

            expected_total = (
                float(subtotal)
                + float(cgst)
                + float(sgst)
            )

            if abs(expected_total - float(grand_total)) > 0.01:

                issues.append(
                    "Grand total does not match subtotal plus taxes."
                )

    except (ValueError, TypeError):

        issues.append("Invalid invoice summary values.")

    return issues


# ==========================================
# 6. HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# 7. UPLOAD AND PROCESS INVOICE
# ==========================================

@app.route("/upload", methods=["POST"])
def upload_invoice():

    if "invoice" not in request.files:

        return "No invoice file selected."

    file = request.files["invoice"]

    if file.filename == "":

        return "Please select an invoice."

    if not allowed_file(file.filename):

        return "Invalid file type. Upload PDF or image."

    filename = secure_filename(file.filename)

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    try:

        # Step 1: Save uploaded invoice

        file.save(file_path)

        print("Invoice uploaded successfully.")

        # Step 2: Extract invoice text using OCR

        invoice_text = extract_invoice_text(file_path)

        if not invoice_text.strip():

            return "Unable to extract invoice text."

        print("OCR extraction completed.")

        # Step 3: Extract invoice details using Gemini

        invoice_details = extract_invoice_details(
            invoice_text
        )

        print("Gemini extraction completed.")

        print("EXTRACTED DATA:")

        print(json.dumps(
            invoice_details,
            indent=4
        ))

        # Step 4: Validate invoice details

        validation_issues = validate_invoice(
            invoice_details
        )

        # Step 5: Determine review status

        if validation_issues:

            review_status = "Needs Human Review"

        else:

            review_status = "No Issues Detected"

        print("VALIDATION RESULTS:")

        print(validation_issues)

        # Step 6: Display results

        return render_template(
            "result.html",
            invoice=invoice_details,
            filename=filename,
            validation_issues=validation_issues,
            review_status=review_status
        )

    except Exception as error:

        print("Invoice processing error:", error)

        return (
            f"Invoice processing failed: {error}"
        )


# ==========================================
# 8. APPLICATION START
# ==========================================

if __name__ == "__main__":

    app.run(debug=True)
