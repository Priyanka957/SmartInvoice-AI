import re


# --------------------------------------------------
# HELPER FUNCTION: EXTRACT AMOUNT
# --------------------------------------------------

def clean_amount(value):

    return float(
        value.replace(",", "").replace("₹", "").strip()
    )


# --------------------------------------------------
# EXTRACT INVOICE DETAILS
# --------------------------------------------------

def extract_invoice_details(extracted_text):

    details = {}

    # Vendor
    vendor_match = re.search(
        r'(?:Vendor|Supplier|From)\s*:\s*(.*?)'
        r'(?=\s+(?:Invoice Ref|Invoice Number|Invoice No\.?|'
        r'Bill No\.?|Invoice Date)\s*:|$)',
        extracted_text,
        re.IGNORECASE | re.DOTALL
    )

    vendor = vendor_match.group(1).strip() if vendor_match else None

    if vendor and vendor.lower().strip(" []") in [
        "not shown", "unknown", "none", "n/a", "na"
    ]:
        vendor = None

    details["vendor"] = vendor

    # Invoice Number
    invoice_match = re.search(
        r'(?:Invoice Ref|Invoice Number|Invoice No\.?|Bill No\.?)'
        r'\s*:\s*([A-Z0-9-]+)',
        extracted_text,
        re.IGNORECASE
    )

    details["invoice_number"] = (
        invoice_match.group(1).strip()
        if invoice_match else None
    )

    # Invoice Date
    date_match = re.search(
        r'(?:Invoice Date|Date of Issue)\s*:\s*(.*?)'
        r'(?=\s+(?:Due Date|Payment Due)\s*:|$)',
        extracted_text,
        re.IGNORECASE
    )

    details["invoice_date"] = (
        date_match.group(1).strip()
        if date_match else None
    )

    # Due Date
    due_match = re.search(
        r'(?:Payment Due|Due Date)\s*:\s*(.*?)'
        r'(?=\s+(?:Bill To|Customer|Invoice Items|Description)\s*:|$)',
        extracted_text,
        re.IGNORECASE
    )

    details["due_date"] = (
        due_match.group(1).strip()
        if due_match else None
    )

    # Customer
    customer_match = re.search(
        r'(?:Customer|Bill To)\s*:\s*(.*?)'
        r'(?=\s+(?:Currency|Description|Invoice Items|'
        r'Subtotal|Tax|TOTAL DUE|Grand Total)\b|$)',
        extracted_text,
        re.IGNORECASE | re.DOTALL
    )

    details["customer"] = (
        customer_match.group(1).strip()
        if customer_match else None
    )

    return details


# --------------------------------------------------
# EXTRACT LINE ITEMS
# --------------------------------------------------

def extract_line_items(extracted_text):

    items = []

    # Format 1: Label-based DOCX/TXT invoice

    labelled_pattern = (
        r'Description\s*:\s*(.*?)\s+'
        r'Quantity\s*:\s*(\d+)\s+'
        r'Unit Price\s*:\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{1,2})?)\s+'
        r'Line Total\s*:\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{1,2})?)'
    )

    matches = re.finditer(
        labelled_pattern,
        extracted_text,
        re.IGNORECASE | re.DOTALL
    )

    for match in matches:

        items.append({

            "description": match.group(1).strip(),

            "quantity": int(match.group(2)),

            "unit_price": clean_amount(match.group(3)),

            "line_total": clean_amount(match.group(4))

        })

    # If labelled items were found, return them
    if items:
        return items

    # Format 2: Existing PDF invoice format

    pattern = (
        r'([A-Za-z][A-Za-z0-9 ,/&().-]*?)\s+'
        r'(\d+)\s+'
        r'(?:(?:INR|Rs\.?|₹)\s*)?'
        r'([\d,]+(?:\.\d{1,2})?)\s+'
        r'(?:(?:INR|Rs\.?|₹)\s*)?'
        r'([\d,]+(?:\.\d{1,2})?)'
    )

    matches = re.finditer(
        pattern,
        extracted_text,
        re.IGNORECASE
    )

    for match in matches:

        items.append({

            "description": match.group(1).strip(),

            "quantity": int(match.group(2)),

            "unit_price": clean_amount(match.group(3)),

            "line_total": clean_amount(match.group(4))

        })

    return items


# --------------------------------------------------
# EXTRACT INVOICE TOTALS
# --------------------------------------------------

def extract_invoice_totals(extracted_text):

    totals = {}

    currency = r'(?:(?:INR|Rs\.?|₹)\s*)?'

    amount = r'([\d,]+(?:\.\d{1,2})?)'

    # Subtotal
    subtotal_match = re.search(
        r'\bSubtotal\s*:?\s*'
        + currency + amount,
        extracted_text,
        re.IGNORECASE
    )

    totals["subtotal"] = (
        clean_amount(subtotal_match.group(1))
        if subtotal_match else None
    )

    # Tax
    tax_match = re.search(
        r'\b(?:Tax|GST|VAT)'
        r'(?:\s*\(\s*\d+%?\s*\))?\s*:?\s*'
        + currency + amount,
        extracted_text,
        re.IGNORECASE
    )

    totals["tax"] = (
        clean_amount(tax_match.group(1))
        if tax_match else None
    )

    # Grand Total
        # Grand Total

    # First, search for specific grand-total labels
    total_match = re.search(
        r'\b(?:Grand Total|Total Amount|Invoice Total|'
        r'Total Due|Amount Due|Balance Due)'
        r'\s*:?\s*'
        + currency + amount,
        extracted_text,
        re.IGNORECASE
    )

    # Fallback: search for standalone Total
    # Avoid matching Line Total
    if not total_match:

        total_match = re.search(
            r'(?<!Line )(?<!Sub)\bTotal\s*:?\s*'
            + currency + amount,
            extracted_text,
            re.IGNORECASE
        )

    totals["grand_total"] = (
        clean_amount(total_match.group(1))
        if total_match else None
    )

    return totals


# --------------------------------------------------
# VALIDATE INVOICE
# --------------------------------------------------

def validate_invoice(items, totals):

    validation_results = []

    # Validate line items
    for item in items:

        calculated_total = (
            item["quantity"] * item["unit_price"]
        )

        if round(calculated_total, 2) == round(item["line_total"], 2):

            status = "PASS"

            message = (
                f'{item["description"]}: Line total is correct.'
            )

        else:

            status = "FAIL"

            message = (
                f'{item["description"]}: Expected '
                f'₹{calculated_total:.2f}, but invoice shows '
                f'₹{item["line_total"]:.2f}.'
            )

        validation_results.append({

            "check": f'Line item: {item["description"]}',

            "status": status,

            "message": message

        })

    # Validate subtotal
    calculated_subtotal = sum(
        item["line_total"] for item in items
    )

    if totals["subtotal"] is not None:

        if round(calculated_subtotal, 2) == round(totals["subtotal"], 2):

            status = "PASS"

            message = "Subtotal matches the sum of line items."

        else:

            status = "FAIL"

            message = (
                f"Expected subtotal ₹{calculated_subtotal:.2f}, "
                f"but invoice shows ₹{totals['subtotal']:.2f}."
            )

        validation_results.append({

            "check": "Subtotal validation",

            "status": status,

            "message": message

        })

    # Validate grand total
    if (
        totals["subtotal"] is not None
        and totals["tax"] is not None
        and totals["grand_total"] is not None
    ):

        calculated_grand_total = (
            totals["subtotal"] + totals["tax"]
        )

        if round(calculated_grand_total, 2) == round(
            totals["grand_total"], 2
        ):

            status = "PASS"

            message = "Grand total matches subtotal plus tax."

        else:

            status = "FAIL"

            message = (
                f"Expected grand total ₹{calculated_grand_total:.2f}, "
                f"but invoice shows ₹{totals['grand_total']:.2f}."
            )

        validation_results.append({

            "check": "Grand total validation",

            "status": status,

            "message": message

        })

    return validation_results