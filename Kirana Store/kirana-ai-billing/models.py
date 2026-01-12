import sqlite3
from datetime import datetime

DB_PATH = "database.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            total REAL NOT NULL,
            notes TEXT,
            FOREIGN KEY(customer_id) REFERENCES customers(id)
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            qty REAL NOT NULL,
            price REAL NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY(invoice_id) REFERENCES invoices(id)
        )
        """
    )

    conn.commit()
    conn.close()


def add_customer(name, phone, address):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customers (name, phone, address) VALUES (?, ?, ?)",
        (name, phone, address),
    )
    conn.commit()
    conn.close()


def get_customers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def add_invoice(customer_id, date, total, notes, items):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO invoices (customer_id, date, total, notes) VALUES (?, ?, ?, ?)",
        (customer_id, date.isoformat(), total, notes),
    )
    invoice_id = cursor.lastrowid

    cursor.executemany(
        """
        INSERT INTO invoice_items (invoice_id, name, qty, price, amount)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (invoice_id, item["name"], item["qty"], item["price"], item["amount"])
            for item in items
        ],
    )

    conn.commit()
    conn.close()
    return invoice_id


def get_invoice(invoice_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT invoices.*, customers.name AS customer_name, customers.phone AS customer_phone,
               customers.address AS customer_address
        FROM invoices
        JOIN customers ON invoices.customer_id = customers.id
        WHERE invoices.id = ?
        """,
        (invoice_id,),
    )
    invoice_row = cursor.fetchone()
    if not invoice_row:
        conn.close()
        return None, None

    invoice = {
        "id": invoice_row["id"],
        "date": invoice_row["date"],
        "total": invoice_row["total"],
        "notes": invoice_row["notes"],
    }
    customer = {
        "id": invoice_row["customer_id"],
        "name": invoice_row["customer_name"],
        "phone": invoice_row["customer_phone"],
        "address": invoice_row["customer_address"],
    }

    conn.close()
    return invoice, customer


def get_invoice_items(invoice_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name, qty, price, amount FROM invoice_items WHERE invoice_id = ?",
        (invoice_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_invoices_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) AS total_invoices, SUM(total) AS total_revenue FROM invoices")
    summary = cursor.fetchone()
    cursor.execute(
        """
        SELECT invoices.id, invoices.date, invoices.total, customers.name AS customer_name
        FROM invoices
        JOIN customers ON invoices.customer_id = customers.id
        ORDER BY invoices.id DESC
        LIMIT 5
        """
    )
    recent = cursor.fetchall()
    conn.close()

    return {
        "total_invoices": summary["total_invoices"] or 0,
        "total_revenue": summary["total_revenue"] or 0,
        "recent": recent,
    }
