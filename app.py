import streamlit as st
import csv
import io

from extraction import (
    extract_text_from_file,
    DocumentExtractionError
)

from invoice_parser import (
    extract_invoice_details,
    extract_line_items,
    extract_invoice_totals,
    validate_invoice
)

from database import (
    check_duplicate_in_db,
    save_invoice,
    get_all_invoices
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SmartInvoice AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #F3F6FB;
}

/* Main content spacing */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Main headings */

h1 {
    color: #172B4D;
    font-weight: 800;
}

h2, h3 {
    color: #23395D;
    font-weight: 700;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #14243A;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Sidebar radio buttons */

[data-testid="stSidebar"] .stRadio label {
    color: #FFFFFF;
    font-weight: 500;
}

/* Metric cards */

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #E1E8F0;
    box-shadow: 0 3px 10px rgba(0,0,0,0.04);
}

/* File uploader */

[data-testid="stFileUploader"] {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #DCE5F0;
}

/* Data tables */

[data-testid="stDataFrame"] {
    border-radius: 10px;
    border: 1px solid #E1E8F0;
}

/* Buttons */

.stButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 18px;
    font-weight: 600;
}

/* Divider */

hr {
    border-color: #DCE5F0;
}

/* Captions */

.stCaption {
    color: #64748B;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# REMEMBER UPLOADED INVOICE
# --------------------------------------------------

def remember_uploaded_file():

    uploaded = st.session_state.get("invoice_uploader")

    if uploaded is not None:

        st.session_state["last_uploaded_file"] = {
            "name": uploaded.name,
            "data": uploaded.getvalue()
        }

   

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 📄 SmartInvoice AI")

    st.caption("Invoice Processing System")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Upload Invoice",
            "Invoice History"
        ]
    )

    st.divider()

    st.caption("AI-Powered Invoice Verification")


# --------------------------------------------------
# FETCH DATABASE RECORDS
# --------------------------------------------------

invoices = get_all_invoices()


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

if page == "Dashboard":

    st.title("Welcome to SmartInvoice AI")

    st.write(
        "Manage, extract and verify your invoices "
        "with intelligent document processing."
    )

    st.divider()

    st.subheader("Dashboard Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Saved Invoices",
            len(invoices)
        )

    with col2:
        st.metric(
            "Document Processing",
            "PDF | DOCX | TXT",
            help="Supports text-based PDFs, scanned PDFs (OCR), DOCX and TXT documents."
        )

    with col3:
        st.metric(
            "OCR Support",
            "Enabled",
            help="Tesseract OCR is used for scanned invoices."
        )

    st.divider()

    st.subheader("What SmartInvoice AI Can Do")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.markdown("### 📤 Invoice Extraction")

            st.write(
                "Upload PDF invoices and automatically "
                "extract vendor details, invoice numbers, "
                "dates and line items."
            )

        with st.container(border=True):

            st.markdown("### ✅ Invoice Validation")

            st.write(
                "Verify line-item calculations, subtotal, "
                "tax and grand total."
            )

    with col2:

        with st.container(border=True):

            st.markdown("### 🔍 Duplicate Detection")

            st.write(
                "Identify previously uploaded invoices "
                "and prevent duplicate database records."
            )

        with st.container(border=True):

            st.markdown("### 📚 Invoice History")

            st.write(
                "View saved invoice records and search "
                "using vendor names or invoice numbers."
            )

    st.divider()

    st.info(
        "Get started by selecting Upload Invoice "
        "from the sidebar."
    )




# --------------------------------------------------
# UPLOAD INVOICE PAGE
# --------------------------------------------------

elif page == "Upload Invoice":

    st.title("📤 Upload Invoice")

    st.write(
        "Upload your invoice document to extract "
        "and verify its information automatically."
    )

    st.divider()

    # Support PDF, DOCX and TXT
        # Support PDF, DOCX and TXT
    uploaded_file = st.file_uploader(
        "Choose your invoice document",
        type=["pdf", "docx", "txt"],
        help="Supported formats: PDF, scanned PDF, DOCX and TXT",
        key="invoice_uploader",
        on_change=remember_uploaded_file
    )

    # Restore previously uploaded invoice after navigation
    if uploaded_file is None:

        saved_file = st.session_state.get("last_uploaded_file")

        if saved_file is not None:

            uploaded_file = io.BytesIO(saved_file["data"])
            uploaded_file.name = saved_file["name"]

    # Check whether an invoice is available
    if uploaded_file is None:

        st.info(
            "📤 Please upload an invoice file to continue."
        )

    

    else:

        # ------------------------------------------
        # DOCUMENT EXTRACTION
        # ------------------------------------------

        try:

            with st.spinner("Extracting document information..."):

                extracted_text = extract_text_from_file(
                    uploaded_file
                )

        except DocumentExtractionError as e:

            st.error(str(e))
            st.stop()

        except Exception:

            st.error(
                "Unable to process this document. "
                "Please upload a valid PDF, DOCX or TXT file."
            )

            st.stop()

        # ------------------------------------------
        # EMPTY DOCUMENT CHECK
        # ------------------------------------------

        if not extracted_text or not extracted_text.strip():

            st.warning(
                "No readable content found in this document. "
                "Please upload another document."
            )

            st.stop()

        # ------------------------------------------
        # INVOICE DOCUMENT CHECK
        # ------------------------------------------

        invoice_keywords = [
            "invoice",
            "bill to",
            "invoice number",
            "invoice no",
            "invoice date",
            "subtotal",
            "grand total",
            "payment due",
            "tax"
        ]

        text_lower = extracted_text.lower()

        matched_keywords = [
            keyword
            for keyword in invoice_keywords
            if keyword in text_lower
        ]

        if len(matched_keywords) < 2:

            st.error(
                "❌ Wrong document uploaded! "
                "This document does not appear to be an invoice. "
                "Please upload the correct invoice file."
            )

            st.stop()

        st.success("Invoice document uploaded successfully!")

        # ------------------------------------------
        # EXTRACT INVOICE INFORMATION
        # ------------------------------------------

        try:

            invoice_details = extract_invoice_details(
                extracted_text
            )

            items = extract_line_items(
                extracted_text
            )

            totals = extract_invoice_totals(
                extracted_text
            )

        except Exception:

            st.error(
                "Unable to extract invoice information. "
                "Please upload another invoice."
            )

            st.stop()

        # ------------------------------------------
        # INVOICE DETAILS
        # ------------------------------------------

        st.divider()

        st.subheader("📋 Invoice Details")

        col1, col2 = st.columns(2)

        with col1:

            st.write(
                "**Vendor:**",
                invoice_details["vendor"]
            )

            st.write(
                "**Invoice Number:**",
                invoice_details["invoice_number"]
            )

            st.write(
                "**Invoice Date:**",
                invoice_details["invoice_date"]
            )

        with col2:

            st.write(
                "**Due Date:**",
                invoice_details["due_date"]
            )

            st.write(
                "**Customer:**",
                invoice_details["customer"]
            )

        # ------------------------------------------
        # LINE ITEMS
        # ------------------------------------------

        st.divider()

        st.subheader("📦 Extracted Line Items")

        if items:

            display_items = []

            for item in items:

                display_items.append({

                    "Description": item["description"],

                    "Quantity": item["quantity"],

                    "Unit Price (₹)": (
                        f"₹{item['unit_price']:,.2f}"
                    ),

                    "Line Total (₹)": (
                        f"₹{item['line_total']:,.2f}"
                    )

                })

            st.table(display_items)

        else:

            st.warning("No line items detected.")

        # ------------------------------------------
        # INVOICE TOTALS
        # ------------------------------------------

        st.divider()

        st.subheader("💰 Invoice Totals")

        col1, col2, col3 = st.columns(3)

        if totals["subtotal"] is not None:

            col1.metric(
                "Subtotal",
                f"₹{totals['subtotal']:,.2f}"
            )

        else:

            col1.warning("Subtotal not detected")

        if totals["tax"] is not None:

            col2.metric(
                "Tax",
                f"₹{totals['tax']:,.2f}"
            )

        else:

            col2.warning("Tax not detected")

        if totals["grand_total"] is not None:

            col3.metric(
                "Grand Total",
                f"₹{totals['grand_total']:,.2f}"
            )

        else:

            col3.warning("Grand Total not detected")

        # ------------------------------------------
        # INVOICE VALIDATION
        # ------------------------------------------

        st.divider()

        st.subheader("🛡️ Invoice Validation")

        validation_results = validate_invoice(
            items,
            totals
        )

        all_valid = (
            len(validation_results) > 0
            and bool(items)
            and all(
                value is not None
                for value in totals.values()
            )
            and all(
                result["status"] == "PASS"
                for result in validation_results
            )
        )

        for result in validation_results:

            if result["status"] == "PASS":

                st.success(result["message"])

            else:

                st.error(result["message"])

        # ------------------------------------------
        # DUPLICATE DETECTION
        # ------------------------------------------

        st.divider()

        st.subheader("🔍 Duplicate Invoice Detection")

        duplicate_status = check_duplicate_in_db(
            invoice_details
        )

        if duplicate_status == "DUPLICATE":

            st.error("🚨 DUPLICATE INVOICE DETECTED!")

            st.warning(
                "This invoice already exists in the "
                "database. It will not be saved again."
            )

        elif duplicate_status == "REVIEW":

            st.warning(
                "Vendor name or invoice number is missing. "
                "Manual review is required."
            )

        elif duplicate_status == "NEW":

            if all_valid:

                save_invoice(
                    invoice_details,
                    totals
                )

                st.success(
                    "✅ NEW INVOICE! "
                    "Invoice saved successfully."
                )

            else:

                st.error(
                    "Invoice validation failed. "
                    "The invoice was not saved."
                )


# --------------------------------------------------
# INVOICE HISTORY PAGE
# --------------------------------------------------


# --------------------------------------------------
# INVOICE HISTORY PAGE
# --------------------------------------------------

elif page == "Invoice History":

    st.title("📚 Invoice History")

    st.write(
        "View, search and download previously processed invoices."
    )

    st.divider()

    invoices = get_all_invoices()

    if invoices:

        st.metric(
            "Total Saved Invoices",
            len(invoices)
        )

        st.divider()

        search_query = st.text_input(
            "🔍 Search by Vendor or Invoice Number",
            placeholder="Enter vendor name or invoice number..."
        )

        filtered_invoices = []

        for invoice in invoices:

            vendor = str(invoice[1]).lower()

            invoice_number = str(invoice[2]).lower()

            if (
                search_query.lower() in vendor
                or search_query.lower() in invoice_number
            ):

                filtered_invoices.append(invoice)

        st.write(
            f"Showing {len(filtered_invoices)} invoice(s)"
        )

        if filtered_invoices:

            invoice_data = []

            for invoice in filtered_invoices:

                invoice_data.append({

                    "ID": invoice[0],

                    "Vendor Name": invoice[1],

                    "Invoice Number": invoice[2],

                    "Invoice Date": invoice[3],

                    "Grand Total (₹)": (
                        f"₹{invoice[4]:,.2f}"
                    )

                })

            st.dataframe(
                invoice_data,
                use_container_width=True,
                hide_index=True
            )

            # --------------------------------------
            # DOWNLOAD INVOICE HISTORY AS CSV
            # --------------------------------------

            st.divider()

            st.subheader("📥 Export Invoice History")

            csv_buffer = io.StringIO()

            writer = csv.writer(csv_buffer)

            # CSV headings
            writer.writerow([
                "ID",
                "Vendor Name",
                "Invoice Number",
                "Invoice Date",
                "Grand Total (INR)"
            ])

            # Add filtered invoice records
            for invoice in filtered_invoices:

                writer.writerow([
                    invoice[0],
                    invoice[1],
                    invoice[2],
                    invoice[3],
                    invoice[4]
                ])

            csv_data = "\ufeff" + csv_buffer.getvalue()

            st.download_button(
                label="⬇️ Download Invoice History (CSV)",
                data=csv_data,
                file_name="SmartInvoice_Invoice_History.csv",
                mime="text/csv",
                key="download_invoice_history"
            )

        else:

            st.warning("No matching invoices found.")

    else:

        st.info("No invoice history available yet.")
