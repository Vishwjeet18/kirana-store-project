# Kirana AI Billing

A lightweight Flask app for generating invoices, PDF bills, and WhatsApp share links for local kirana shops.

## Features
- Customer management
- Invoice creation with itemized billing
- PDF invoice generation
- WhatsApp sharing link
- AI-style item suggestions (rule-based)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Notes
- The SQLite database is created automatically in `database.db`.
- Generated PDFs are stored in `static/pdfs`.
