def check_duplicate_invoice(invoice_details, existing_invoices):

    vendor = invoice_details.get("vendor")
    invoice_number = invoice_details.get("invoice_number")

    if not vendor or not invoice_number:
        return "REVIEW"

    for invoice in existing_invoices:

        if (
            invoice["vendor"].strip().lower() == vendor.strip().lower()
            and
            invoice["invoice_number"].strip().lower() == invoice_number.strip().lower()
        ):
            return "DUPLICATE"

    return "NEW"