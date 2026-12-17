# SmartInvoice AI
### Challenge: The Invoice That Almost Got Paid
**Developer:** Aavula Priyanka

---

## 1. The Problem, in My Words

Businesses receive invoices from different suppliers in formats such as PDFs, scanned documents, and text files.

Manually checking every invoice takes time and can lead to mistakes. An invoice might contain incorrect totals, missing information, or duplicate payment requests.

The goal of this project is to build a system that automatically extracts invoice information, checks calculations, identifies duplicate invoices, and highlights invoices that need human review before payment.

SmartInvoice AI helps make invoice verification faster and more reliable.

---

## 2. Questions I Asked (and the Answers), and Questions I'd Still Ask

### Questions I Asked

**1. How can invoice information be extracted automatically?**

I used Python libraries such as pdfplumber and python-docx to extract text from documents. For scanned PDFs, I used Tesseract OCR.

**2. How can the system identify incorrect invoice calculations?**

I implemented validation checks to compare:
- Quantity × Unit Price = Line Total
- Sum of Line Totals = Subtotal
- Subtotal + Tax = Grand Total

**3. How can duplicate invoices be identified?**

I used SQLite to store invoice records and check whether an invoice with the same vendor and invoice number already exists.

**4. What should happen when invoice information is missing or incorrect?**

The system identifies validation failures and missing information so that the invoice can be reviewed by a human instead of being automatically saved.

### Questions I'd Still Ask

- How should the system handle invoices with different currencies?
- How can extraction accuracy be improved for poor-quality scanned documents?
- How should invoices with different tax formats be handled?
- How can the system support multiple users with different permissions?
- How can it integrate with an existing accounting or payment system?

---

## 3. Assumptions I Made

- An invoice should contain important information such as vendor name, invoice number, invoice date, and invoice totals.
- Vendor name and invoice number are used to identify potential duplicate invoices.
- Invoice calculations should be mathematically consistent.
- Missing or inconsistent information should require human review.
- Supported document formats are PDF, DOCX, and TXT.
- The system is designed as an invoice verification assistant, not as a replacement for human approval.

---

## 4. What I Built and How to Run It

### What I Built

SmartInvoice AI is a Python-based invoice extraction and verification application developed using Streamlit.

### Key Features

- **Multiple File Formats:** Upload PDF, scanned PDF, DOCX, and TXT invoices.
- **Text Extraction:** Extract invoice information using pdfplumber and python-docx.
- **OCR Support:** Use Tesseract OCR to process scanned PDF documents.
- **Invoice Details Extraction:** Identify vendor, invoice number, invoice date, due date, and customer.
- **Line Item Extraction:** Extract item descriptions, quantities, unit prices, and line totals.
- **Calculation Validation:** Verify invoice calculations and totals.
- **Duplicate Detection:** Identify previously saved invoices using vendor name and invoice number.
- **Human Review:** Highlight missing information and validation failures.
- **Invoice History:** Store and view invoice records using SQLite.
- **CSV Export:** Export invoice history for further analysis.

### Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| pdfplumber | PDF text extraction |
| Tesseract OCR | Scanned document processing |
| pdf2image | Convert PDF pages into images for OCR |
| python-docx | DOCX text extraction |
| Regular Expressions | Extract invoice fields |
| SQLite | Store invoice records |
| Pandas | Display invoice data |
| CSV | Export invoice history |

### Project Structure

```text
SmartInvoice-AI/
│
├── app.py
├── extraction.py
├── invoice_parser.py
├── validation.py
├── database.py
├── requirements.txt
├── README.md
├── invoices.db
│
└── sample_invoices/
```

### How to Run the Project Locally

**Step 1: Clone the repository**

```bash
git clone https://github.com/Priyanka957/SmartInvoice-AI.git
```

**Step 2: Navigate to the project folder**

```bash
cd SmartInvoice-AI
```

**Step 3: Create a virtual environment**

```bash
python -m venv venv
```

**Step 4: Activate the virtual environment**

Windows:

```bash
venv\Scripts\activate
```

**Step 5: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 6: Configure OCR dependencies**

For scanned PDF processing, install Tesseract OCR and Poppler and configure their executable paths in `extraction.py` if they are not already available in your system PATH.

**Step 7: Run the application**

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 5. How I Checked It Works

I manually tested the application using different invoice documents and scenarios.

| Test Scenario | Expected Behaviour |
|---|---|
| Valid invoice | Extract information and validate calculations |
| Duplicate invoice | Identify the previously saved invoice |
| Missing vendor information | Flag the invoice for review |
| Incorrect invoice totals | Show validation failure |
| Scanned PDF | Attempt text extraction using OCR |
| DOCX invoice | Extract invoice information |
| TXT invoice | Extract invoice information |
| Unsupported or incorrect file | Display an appropriate error message |
| Invoice history | Display saved invoice records |
| CSV export | Download invoice history |

### Validation Checks

The application performs the following checks:

1. Quantity multiplied by unit price should equal the line total.
2. Sum of line totals should equal the subtotal.
3. Subtotal plus tax should equal the grand total.

An invoice is saved only when the required information and validation checks are successful and it is not identified as a duplicate.

---

## 6. How I Used AI Tools

I used ChatGPT as a development assistant throughout this project.

AI assistance helped me:

- Understand the problem and plan the application structure.
- Understand Python libraries used for document processing.
- Debug PDF extraction and OCR-related issues.
- Improve regular expressions for extracting invoice details.
- Understand invoice validation and duplicate detection logic.
- Troubleshoot Streamlit session-state and navigation issues.
- Review code and understand error messages.
- Improve project documentation.

I tested the suggested changes, modified the code, and checked the application using different invoice documents.

AI was used to support my learning and development, while I remained responsible for implementing and testing the application.

---

## 7. What I'd Do Next With More Time

If I had more time, I would improve the application by adding:

- More accurate AI-based invoice field extraction.
- Better handling of complex scanned invoices and low-quality images.
- Support for multiple currencies and tax formats.
- More advanced duplicate detection.
- User authentication and role-based access.
- An approval workflow for invoices requiring human review.
- Integration with accounting and payment systems.
- More automated test cases and improved error reporting.

---

## 8. Demo

**Live Application:**

https://smartinvoice-ai-yai8dyyc9vjqej8rzdwio4.streamlit.app/

**GitHub Repository:**

https://github.com/Priyanka957/SmartInvoice-AI

**3–5 Minute Demo Video:**

[Add your demo video link here]

---

### Author

**Aavula Priyanka**

GitHub: https://github.com/Priyanka957

LinkedIn: https://www.linkedin.com/in/aavulapriyanka/