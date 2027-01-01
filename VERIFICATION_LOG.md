# SmartDocs – Invoice Verification Log

## 1. Purpose

This document records the testing performed on the SmartDocs invoice-processing application using five sample invoices.

The objective was to verify invoice data extraction, mathematical validation, and identification of invoices that require human review.

## 2. Test Results

| Test | Invoice Scenario | Expected Result | Actual Result |
|---|---|---|---|
| 1 | Clean valid invoice | Extract invoice details correctly and show no validation issues. | Passed – No Issues Detected. |
| 2 | Line amount mismatch | Identify the mismatch between quantity × rate and the printed line amount. | Passed – Mismatch detected and marked Needs Human Review. |
| 3 | Missing quantity | Identify the missing quantity and flag the invoice for review. | Passed – Missing quantity identified. |
| 4 | Duplicate invoice number | Check whether the application identifies an invoice number already used in another invoice. | Limitation – Duplicate detection across previously processed invoices is not implemented. |
| 5 | Messy invoice layout | Extract invoice information and check mathematical consistency. | Passed – Invoice information was extracted and mathematical validation was performed. |

## 3. Detailed Test Observations

### Test 1 – Clean Valid Invoice
- Uploaded a valid sample invoice.
- Checked seller details, buyer details, invoice number, dates, line items and totals.
- Verified the extracted information against the original invoice.
- Result: No Issues Detected.

### Test 2 – Line Amount Mismatch
- Uploaded an invoice containing an incorrect line-item amount.
- Checked the quantity, rate and printed amount.
- The application identified the mathematical mismatch.
- Result: Needs Human Review.

### Test 3 – Missing Quantity
- Uploaded an invoice containing a line item with a missing quantity.
- Checked whether the application identified the missing information.
- Result: Missing quantity was flagged for human review.

### Test 4 – Duplicate Invoice Number
- Uploaded an invoice containing an invoice number used in another sample.
- The application processed the invoice.
- Duplicate detection across previously processed invoices is not currently implemented.
- Result: Identified as a feature limitation.

### Test 5 – Messy Invoice Layout
- Uploaded a sample invoice with a less structured layout.
- Checked the extracted invoice details and mathematical calculations.
- Result: Information was extracted and validation was performed.

## 4. Overall Observations

- The application successfully processes the five sample invoice scenarios.
- OCR and AI extraction are used to convert invoice documents into structured information.
- Mathematical inconsistencies and missing information can be flagged for human review.
- Duplicate invoice detection across previously processed invoices is not implemented.
- AI-extracted information must be checked by a human before payment approval.

## 5. Conclusion

Testing demonstrated the core invoice extraction and validation workflow of SmartDocs.

The application supports invoice review by identifying missing information and mathematical inconsistencies. It is intended to assist accounts clerks and does not independently approve payments or verify invoice authenticity.