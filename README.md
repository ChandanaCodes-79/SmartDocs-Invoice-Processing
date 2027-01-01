# The Invoice That Almost Got Paid

**Project:** SmartDocs - AI-Powered Invoice Processing Application  
**Developer:** Chandana Kadiyam

## 1. The Problem, in My Words

The application helps accounts clerks process supplier invoices by extracting important information from PDF and image files.

Manually checking every invoice can take time, and mistakes in invoice amounts or totals may go unnoticed.

SmartDocs uses OCR and AI to extract invoice information, display it in a structured format, and identify potential inconsistencies that require human review.

## 2. Questions Asked and Answers

The following are important questions that should be clarified with the council:

1. Which invoice formats should the application support?
2. Which invoice fields are mandatory?
3. What validation rules should be applied?
4. How should duplicate invoices be identified?
5. Who has the authority to approve an invoice?
6. Should the application integrate with an existing accounting system?

These questions require confirmation from the council. No official answers have been provided.

## 3. Assumptions Made

- Invoices are uploaded as PDF or image files.
- OCR is used to read invoice text.
- AI is used to extract structured invoice information.
- Extracted information should be checked before payment approval.
- Mathematical inconsistencies should be flagged for human review.
- AI-extracted information should not be treated as automatically verified or proof of invoice authenticity.

## 4. What I Built and How to Run It

### Technologies Used

- Python
- Flask
- Tesseract OCR
- PDFPlumber
- Pillow
- Google Gemini AI
- HTML and CSS

### Application Workflow

1. The user uploads an invoice in PDF or image format.
2. The application extracts text using OCR.
3. Extracted text is sent to Gemini AI.
4. AI returns structured invoice information.
5. The application performs basic mathematical validation.
6. Extracted information and validation results are displayed.
7. Invoices with detected inconsistencies are marked for human review.

### How to Run

1. Install Python.
2. Install Tesseract OCR.
3. Open the project folder in VS Code.
4. Create and activate a Python virtual environment.
5. Install the required Python packages.
6. Create a `.env` file and configure the `GEMINI_API_KEY`.
7. Run the application:

```bash
python app.py