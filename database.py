import sqlite3
import os


# Connect to the SQLite database
def connect_db():

    connection = sqlite3.connect("invoices.db")

    return connection


# Create the invoices table
def create_table():

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor TEXT NOT NULL,
            invoice_number TEXT NOT NULL,
            invoice_date TEXT,
            grand_total REAL
        )
    """)

    connection.commit()
    connection.close()

# Save invoice details into the database
# Save invoice only if it is not a duplicate
def save_invoice(invoice_details, totals):

    duplicate_status = check_duplicate_in_db(invoice_details)

    if duplicate_status == "DUPLICATE":
        print("Duplicate invoice! Not saved.")
        return

    if duplicate_status == "REVIEW":
        print("Missing vendor or invoice number. Cannot save.")
        return

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO invoices (
            vendor,
            invoice_number,
            invoice_date,
            grand_total
        )
        VALUES (?, ?, ?, ?)
    """, (
        invoice_details.get("vendor"),
        invoice_details.get("invoice_number"),
        invoice_details.get("invoice_date"),
        totals.get("grand_total")
    ))

    connection.commit()
    connection.close()

    print("Invoice saved successfully!")
    
# Check duplicate invoice in SQLite
def check_duplicate_in_db(invoice_details):

    vendor = invoice_details.get("vendor")
    invoice_number = invoice_details.get("invoice_number")

    if not vendor or not invoice_number:
        return "REVIEW"

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM invoices
        WHERE LOWER(TRIM(vendor)) = LOWER(TRIM(?))
        AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
    """, (vendor, invoice_number))

    result = cursor.fetchone()

    connection.close()

    if result:
        return "DUPLICATE"

    return "NEW"
# Call the function
create_table()

print("Database and invoices table created successfully!")
print("Database location:", os.path.abspath("invoices.db"))
print("Database exists:", os.path.exists("invoices.db"))


# Fetch all invoices from SQLite
def get_all_invoices():

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            vendor,
            invoice_number,
            invoice_date,
            grand_total
        FROM invoices
        ORDER BY id DESC
    """)

    invoices = cursor.fetchall()

    connection.close()

    return invoices
