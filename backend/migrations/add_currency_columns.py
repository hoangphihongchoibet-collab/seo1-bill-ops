"""
Migration: Add currency / exchange_rate / total_vnd / total_usdt columns to invoices.

Also backfills these fields for existing invoices by parsing the saved invoice_text.

Usage:
    cd backend
    source venv/bin/activate
    PYTHONPATH=. python migrations/add_currency_columns.py
"""
import re
from sqlalchemy import text

from database.db import db
from app import create_app
from models.invoice import Invoice


def _add_columns():
    inspector = db.inspect(db.engine)
    existing = {col['name'] for col in inspector.get_columns('invoices')}

    stmts = []
    if 'currency' not in existing:
        stmts.append("ALTER TABLE invoices ADD COLUMN currency VARCHAR(10)")
    if 'exchange_rate' not in existing:
        stmts.append("ALTER TABLE invoices ADD COLUMN exchange_rate FLOAT")
    if 'total_vnd' not in existing:
        stmts.append("ALTER TABLE invoices ADD COLUMN total_vnd FLOAT")
    if 'total_usdt' not in existing:
        stmts.append("ALTER TABLE invoices ADD COLUMN total_usdt FLOAT")

    for sql in stmts:
        print(f"  - {sql}")
        db.session.execute(text(sql))

    if stmts:
        db.session.commit()
        print(f"✅ Added {len(stmts)} column(s).")
    else:
        print("✅ All columns already present.")


# Parse "Tổng phiếu thanh toán: 1,234 USDT" → (1234.0, 'USDT')
_TOTAL_RE = re.compile(
    r'T[oổ]ng phi[eế]u thanh to[aá]n:\s*([\d.,]+)\s*([A-Za-zĐđ]+)',
    re.IGNORECASE,
)
# Parse "Tổng thành tiền: 28,000,000 VND"
_TOTAL_VND_RE = re.compile(
    r'T[oổ]ng th[aà]nh ti[eề]n:\s*([\d.,]+)\s*VND',
    re.IGNORECASE,
)
# Parse "Tỉ giá ngày dd/mm/yyyy: 1 USDT = 25,500 VND"
_RATE_RE = re.compile(
    r'1\s*USDT\s*=\s*([\d.,]+)\s*VND',
    re.IGNORECASE,
)


def _parse_number(s):
    try:
        return float(s.replace(',', '').strip())
    except (ValueError, AttributeError):
        return None


def _backfill_one(invoice):
    text_body = invoice.invoice_text or ''

    total_match = _TOTAL_RE.search(text_body)
    if not total_match:
        return False

    final_amount = _parse_number(total_match.group(1))
    final_currency = total_match.group(2).upper().replace('VNĐ', 'VND')

    vnd_match = _TOTAL_VND_RE.search(text_body)
    rate_match = _RATE_RE.search(text_body)

    total_vnd = _parse_number(vnd_match.group(1)) if vnd_match else None
    exchange_rate = _parse_number(rate_match.group(1)) if rate_match else None

    # Figure currency + totals
    if final_currency == 'USDT':
        total_usdt = final_amount
        if total_vnd is None and exchange_rate:
            total_vnd = total_usdt * exchange_rate
        # If original was VND (we saw "Tổng thành tiền: X VND"), original currency was VND
        invoice.currency = 'VND' if vnd_match else 'USDT'
    elif final_currency in ('VND', 'VNĐ'):
        total_vnd = final_amount
        total_usdt = (total_vnd / exchange_rate) if exchange_rate else None
        invoice.currency = 'VND'
    else:
        invoice.currency = final_currency
        total_usdt = None

    invoice.total_vnd = total_vnd
    invoice.total_usdt = total_usdt
    invoice.exchange_rate = exchange_rate
    return True


def _backfill():
    invoices = Invoice.query.filter(
        (Invoice.currency.is_(None)) | (Invoice.currency == '')
    ).all()

    if not invoices:
        print("✅ No invoices need backfill.")
        return

    print(f"Backfilling {len(invoices)} invoice(s)...")
    ok, skip = 0, 0
    for inv in invoices:
        if _backfill_one(inv):
            ok += 1
        else:
            skip += 1

    db.session.commit()
    print(f"✅ Backfilled {ok}, skipped {skip} (could not parse invoice_text).")


def run_migration():
    app = create_app()
    with app.app_context():
        print("=== Step 1: Adding columns ===")
        _add_columns()
        print("\n=== Step 2: Backfilling existing rows ===")
        _backfill()
        print("\nDone.")


if __name__ == '__main__':
    run_migration()
