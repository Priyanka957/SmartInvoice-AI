# 📄 SmartInvoice AI
### AI-Powered Invoice Extraction and Verification System

SmartInvoice AI is a Python-based document processing application that automatically extracts, processes, and validates invoice information from PDF, DOCX, and TXT documents, including scanned PDF invoices using OCR.

The application helps identify missing invoice information, incorrect calculations, and duplicate invoices while maintaining invoice records using an SQLite database.

## 🌐 Live Demo

Try the deployed application:

🚀 **[Open SmartInvoice AI](https://smartinvoice-ai-yai8dyyc9vjqej8rzdwio4.streamlit.app/)**

## 🚀 Features

- **Multiple Document Upload:** Upload invoices in PDF, DOCX, and TXT formats.
- **PDF Text Extraction:** Extract invoice content using pdfplumber.
- **OCR Support:** Process scanned PDF invoices using Tesseract OCR.
- **Invoice Information Extraction:** Extract vendor name, invoice number, invoice date, due date, and customer details.
- **Line Item Extraction:** Identify item descriptions, quantities, unit prices, and line totals.
- **Invoice Validation:** Verify line-item calculations, subtotal, tax, and grand total.
- **Duplicate Detection:** Identify previously uploaded invoices and prevent duplicate records.
- **Database Storage:** Store invoice records using SQLite.
- **Invoice History:** View and search previously processed invoices.
- **Error Handling:** Detect empty documents, invalid PDFs, corrupted DOCX files, and incorrect document uploads.

## 🛠️ Technologies Used

- Python
- Streamlit
- pdfplumber
- Tesseract OCR
- pytesseract
- pdf2image
- Pillow
- python-docx
- Regular Expressions (Regex)
- SQLite

## 📂 Project Structure

```text
SmartInvoice-AI/
│
├── app.py
├── extraction.py
├── invoice_parser.py
├── validation.py
├── database.py
├── test_parser.py
├── test_history.py
│
├── requirements.txt
├── README.md
├── .gitignore
│
└── screenshots/
    ├── invoice_extraction.png
    ├── invoice_validation.png
    └── invoice_history.png
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Priyanka957/SmartInvoice-AI.git
```

### 2. Navigate to the project directory

```bash
cd SmartInvoice-AI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Install external OCR dependencies

Install the following separately:

- Tesseract OCR
- Poppler

Configure their executable paths in `extraction.py` according to your system.

### 7. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your web browser.

## 🧪 Testing

The application has been tested using different invoice formats and error scenarios.

| Test Scenario | Result |
|---|---|
| Standard PDF Invoice | PASS |
| Scanned PDF using OCR | PASS |
| DOCX Invoice Extraction | PASS |
| TXT Invoice Extraction | PASS |
| Vendor and Invoice Number Extraction | PASS |
| Line Item Extraction | PASS |
| Invoice Calculation Validation | PASS |
| Duplicate Invoice Detection | PASS |
| Missing Vendor Information | PASS |
| Incorrect Invoice Totals | PASS |
| Wrong Document Detection | PASS |
| Invalid PDF Handling | PASS |
| Corrupted DOCX Handling | PASS |
| Empty TXT File Handling | PASS |

## 📸 Application Screenshots

### 1. Invoice Upload and Extraction

![Invoice Extraction](screenshots/invoice_extraction.png)

### 2. Invoice Validation

![Invoice Validation](screenshots/invoice_validation.png)

### 3. Invoice History

![Invoice History](screenshots/invoice_history.png)

## 💡 Project Objective

The objective of SmartInvoice AI is to simplify invoice processing by automating information extraction and calculation verification.

It reduces repetitive manual work and helps users identify missing information, incorrect invoice calculations, and duplicate invoices that require human review.

## 👩‍💻 Developer

**Priyanka Aavula**

- GitHub: https://github.com/Priyanka957
- LinkedIn: https://www.linkedin.com/in/aavulapriyanka/