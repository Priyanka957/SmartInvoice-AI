from database import get_all_invoices

invoices = get_all_invoices()

print("INVOICE HISTORY")

for invoice in invoices:
    print(invoice)