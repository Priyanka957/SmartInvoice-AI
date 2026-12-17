import sys

from extraction import extract_text_from_pdf

from invoice_parser import (
    extract_invoice_details,
    extract_line_items,
    extract_invoice_totals,
    validate_invoice
)

if len(sys.argv) < 2:
    print("Please provide a PDF file path.")
    sys.exit()

pdf_path = sys.argv[1]

print("DEBUG - PDF Path:", pdf_path)



extracted_text = extract_text_from_pdf(pdf_path)

invoice_details = extract_invoice_details(extracted_text)

items = extract_line_items(extracted_text)

totals = extract_invoice_totals(extracted_text)

print("\nInvoice Details:")
print(invoice_details)

print("\nLine Items:")
print(items)

print("\nInvoice Totals:")
print(totals)

print("\nValidation:")
print(validate_invoice(items, totals))