import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

PDF_DIR = os.path.join("static", "pdfs")


def generate_invoice_pdf(invoice, customer, items):
    os.makedirs(PDF_DIR, exist_ok=True)
    filename = f"invoice_{invoice['id']}.pdf"
    output_path = os.path.join(PDF_DIR, filename)

    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter

    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "Kirana Store Invoice")

    y -= 30
    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Invoice #: {invoice['id']}")
    c.drawString(250, y, f"Date: {invoice['date'][:10]}")

    y -= 20
    c.drawString(50, y, f"Customer: {customer['name']}")
    c.drawString(250, y, f"Phone: {customer['phone'] or '-'}")

    y -= 20
    c.drawString(50, y, f"Address: {customer['address'] or '-'}")

    y -= 30
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Item")
    c.drawString(300, y, "Qty")
    c.drawString(360, y, "Price")
    c.drawString(450, y, "Amount")

    y -= 15
    c.setFont("Helvetica", 10)
    for item in items:
        c.drawString(50, y, str(item["name"]))
        c.drawRightString(330, y, f"{item['qty']}")
        c.drawRightString(410, y, f"{item['price']}")
        c.drawRightString(500, y, f"{item['amount']}")
        y -= 15
        if y < 100:
            c.showPage()
            y = height - 50

    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(500, y, f"Total: Rs. {invoice['total']}")

    if invoice.get("notes"):
        y -= 30
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"Notes: {invoice['notes']}")

    c.showPage()
    c.save()

    return f"/static/pdfs/{filename}"
