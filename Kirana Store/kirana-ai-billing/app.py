from datetime import datetime
import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_file

from models import (
    init_db,
    get_customers,
    add_customer,
    add_invoice,
    get_invoice,
    get_invoice_items,
    get_invoices_summary,
)
from ai_suggestions import get_ai_suggestions
from pdf_generator import generate_invoice_pdf
from whatsapp import create_whatsapp_link


app = Flask(__name__)
app.secret_key = "kirana-secret-key"
app.config["DB_READY"] = False


def normalize_base_url(public_url):
    base = (public_url or "").strip()
    if base:
        return base.rstrip("/")
    return request.host_url.rstrip("/")


def build_pdf_url(pdf_path, public_url):
    base = normalize_base_url(public_url)
    return f"{base}{pdf_path}"


def build_share_url(invoice_id, public_url):
    base = normalize_base_url(public_url)
    return f"{base}{url_for('share_invoice', invoice_id=invoice_id)}"


@app.before_request
def setup_db():
    if not app.config["DB_READY"]:
        init_db()
        app.config["DB_READY"] = True


@app.route("/")
def dashboard():
    summary = get_invoices_summary()
    return render_template("dashboard.html", summary=summary)


@app.route("/customers", methods=["GET", "POST"])
def customers():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        if not name:
            flash("Customer name is required.")
        else:
            add_customer(name, phone, address)
            flash("Customer added.")
            return redirect(url_for("customers"))

    return render_template("customers.html", customers=get_customers())


@app.route("/create-bill", methods=["GET", "POST"])
def create_bill():
    if request.method == "POST":
        customer_id = request.form.get("customer_id")
        notes = request.form.get("notes", "").strip()
        public_url = request.form.get("public_url", "").strip()

        item_names = request.form.getlist("item_name")
        item_qtys = request.form.getlist("item_qty")
        item_prices = request.form.getlist("item_price")

        items = []
        for name, qty, price in zip(item_names, item_qtys, item_prices):
            name = name.strip()
            if not name:
                continue
            try:
                qty_val = float(qty)
                price_val = float(price)
            except ValueError:
                qty_val = 0
                price_val = 0
            amount = round(qty_val * price_val, 2)
            items.append({
                "name": name,
                "qty": qty_val,
                "price": price_val,
                "amount": amount,
            })

        if not customer_id or not items:
            flash("Select a customer and add at least one item.")
            return redirect(url_for("create_bill"))

        total = round(sum(item["amount"] for item in items), 2)
        invoice_id = add_invoice(customer_id, datetime.now(), total, notes, items)

        invoice, customer = get_invoice(invoice_id)
        pdf_path = generate_invoice_pdf(invoice, customer, items)

        share_url = build_share_url(invoice_id, public_url)
        message = f"Invoice #{invoice_id} total Rs. {total}. Download PDF: {share_url}"
        whatsapp_link = create_whatsapp_link(customer["phone"], message)

        return render_template(
            "invoice_view.html",
            invoice=invoice,
            customer=customer,
            items=items,
            pdf_path=pdf_path,
            whatsapp_link=whatsapp_link,
        )

    customers_list = get_customers()
    return render_template(
        "create_bill.html",
        customers=customers_list,
        suggestions=get_ai_suggestions([]),
    )


@app.route("/invoice/<int:invoice_id>")
def invoice_view(invoice_id):
    invoice, customer = get_invoice(invoice_id)
    if not invoice:
        flash("Invoice not found.")
        return redirect(url_for("dashboard"))

    items = get_invoice_items(invoice_id)
    pdf_path = f"/static/pdfs/invoice_{invoice_id}.pdf"
    share_url = build_share_url(invoice_id, request.args.get("public_url", ""))
    message = f"Invoice #{invoice_id} total Rs. {invoice['total']}. Download PDF: {share_url}"
    whatsapp_link = create_whatsapp_link(customer["phone"], message)

    return render_template(
        "invoice_view.html",
        invoice=invoice,
        customer=customer,
        items=items,
        pdf_path=pdf_path,
        whatsapp_link=whatsapp_link,
    )


@app.route("/share/<int:invoice_id>")
def share_invoice(invoice_id):
    invoice, _customer = get_invoice(invoice_id)
    if not invoice:
        flash("Invoice not found.")
        return redirect(url_for("dashboard"))

    return redirect(url_for("download_invoice", invoice_id=invoice_id))


@app.route("/download/<int:invoice_id>")
def download_invoice(invoice_id):
    filename = f"invoice_{invoice_id}.pdf"
    pdf_fs_path = os.path.join("static", "pdfs", filename)
    if not os.path.exists(pdf_fs_path):
        flash("PDF not found.")
        return redirect(url_for("dashboard"))
    return send_file(pdf_fs_path, as_attachment=True, download_name=filename)


if __name__ == "__main__":
    app.run(debug=True)
