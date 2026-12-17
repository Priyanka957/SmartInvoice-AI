import pdfplumber
import pytesseract
import re

from pdf2image import convert_from_bytes
from docx import Document
from io import BytesIO


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\lovel\OneDrive\tesseract.exe"
)

POPPLER_PATH = (
    r"C:\Users\lovel\Downloads\Release-26.09.0-0"
    r"\poppler-26.09.0\Library\bin"
)


# --------------------------------------------------
# CUSTOM EXTRACTION ERROR
# --------------------------------------------------

class DocumentExtractionError(Exception):
    pass


# --------------------------------------------------
# PDF EXTRACTION
# --------------------------------------------------

def extract_text_from_pdf(file_bytes):

    extracted_text = ""

    try:

        with pdfplumber.open(BytesIO(file_bytes)) as pdf:

            for page_number, page in enumerate(pdf.pages):

                text = page.extract_text() or ""

                # Use OCR when a page has insufficient text
                if len(text.strip()) < 30:

                    try:

                        images = convert_from_bytes(
                            file_bytes,
                            first_page=page_number + 1,
                            last_page=page_number + 1,
                            poppler_path=POPPLER_PATH
                        )

                        if images:

                            ocr_text = pytesseract.image_to_string(
                                images[0],
                                lang="eng",
                                config="--oem 3 --psm 6"
                            )

                            # Keep whichever extraction is more useful
                            if len(ocr_text.strip()) > len(text.strip()):
                                text = ocr_text

                    except Exception as e:

                        if not text.strip():
                            raise DocumentExtractionError(
                                f"OCR failed on page {page_number + 1}: {e}"
                            )

                extracted_text += text + "\n"

    except DocumentExtractionError:
        raise

    except Exception as e:

        raise DocumentExtractionError(
            f"Unable to read PDF file: {e}"
        )

    return extracted_text


# --------------------------------------------------
# DOCX EXTRACTION
# --------------------------------------------------

def extract_text_from_docx(file_bytes):

    try:

        document = Document(BytesIO(file_bytes))

        extracted_text = []

        # Extract paragraphs
        for paragraph in document.paragraphs:

            if paragraph.text.strip():
                extracted_text.append(paragraph.text)

        # Extract table contents
        for table in document.tables:

            for row in table.rows:

                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                extracted_text.append(" | ".join(row_text))

        return "\n".join(extracted_text)

    except Exception as e:

        raise DocumentExtractionError(
            f"Unable to read DOCX file: {e}"
        )


# --------------------------------------------------
# TXT EXTRACTION
# --------------------------------------------------

def extract_text_from_txt(file_bytes):

    try:

        try:
            text = file_bytes.decode("utf-8-sig")

        except UnicodeDecodeError:
            text = file_bytes.decode("cp1252")

        return text

    except Exception as e:

        raise DocumentExtractionError(
            f"Unable to read TXT file: {e}"
        )


# --------------------------------------------------
# MAIN DOCUMENT EXTRACTION FUNCTION
# --------------------------------------------------

def extract_text_from_file(uploaded_file):

    if uploaded_file is None:
        raise DocumentExtractionError(
            "Please upload an invoice file."
        )

    filename = uploaded_file.name.lower()

    # Check supported file formats
    allowed_extensions = (".pdf", ".docx", ".txt")

    if not filename.endswith(allowed_extensions):
        raise DocumentExtractionError(
            "Wrong file uploaded! Please upload a PDF, DOCX, or TXT invoice."
        )

    file_bytes = uploaded_file.getvalue()

    if not file_bytes:
        raise DocumentExtractionError(
            "The uploaded file is empty."
        )

    # Keep the rest of your existing extraction code below.

    # Identify file format
    if filename.endswith(".pdf"):

        extracted_text = extract_text_from_pdf(file_bytes)

    elif filename.endswith(".docx"):

        extracted_text = extract_text_from_docx(file_bytes)

    elif filename.endswith(".txt"):

        extracted_text = extract_text_from_txt(file_bytes)

    else:

        raise DocumentExtractionError(
            "Invalid file format. Please upload a PDF, DOCX or TXT file."
        )

    # Check whether readable content exists
    if not extracted_text.strip():

        raise DocumentExtractionError(
            "No readable text found in this document."
        )

    # Correct INR currency symbol misrecognition
    extracted_text = re.sub(
        r'\bn(?=\s*\d)',
        '₹',
        extracted_text
    )

    return extracted_text


# --------------------------------------------------
# BACKWARD COMPATIBILITY
# --------------------------------------------------

def extract_text_from_pdf_file(uploaded_file):

    return extract_text_from_file(uploaded_file)