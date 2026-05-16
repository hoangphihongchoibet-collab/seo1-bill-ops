"""
Migration: Add parsed payment details columns to invoices table

Run this migration to add new columns for storing parsed payment information:
- payment_network (e.g., BEP20, TRC20)
- payment_wallet_address (crypto wallet address)
- payment_bank_name (bank name)
- payment_account_number (bank account number)
- payment_account_holder (account holder name)

Usage:
    python migrations/add_payment_details.py
"""

from database.db import db
from app import create_app
from sqlalchemy import text

def run_migration():
    app = create_app()

    with app.app_context():
        # Check if columns already exist
        inspector = db.inspect(db.engine)
        existing_columns = [col['name'] for col in inspector.get_columns('invoices')]

        migrations = []

        # Add columns if they don't exist
        if 'payment_network' not in existing_columns:
            migrations.append("ALTER TABLE invoices ADD COLUMN payment_network VARCHAR(50)")

        if 'payment_wallet_address' not in existing_columns:
            migrations.append("ALTER TABLE invoices ADD COLUMN payment_wallet_address TEXT")

        if 'payment_bank_name' not in existing_columns:
            migrations.append("ALTER TABLE invoices ADD COLUMN payment_bank_name VARCHAR(120)")

        if 'payment_account_number' not in existing_columns:
            migrations.append("ALTER TABLE invoices ADD COLUMN payment_account_number VARCHAR(50)")

        if 'payment_account_holder' not in existing_columns:
            migrations.append("ALTER TABLE invoices ADD COLUMN payment_account_holder VARCHAR(200)")

        if migrations:
            print(f"Running {len(migrations)} migrations...")
            for sql in migrations:
                print(f"  - {sql}")
                db.session.execute(text(sql))

            db.session.commit()
            print("✅ Migration completed successfully!")
        else:
            print("✅ All columns already exist. No migration needed.")

if __name__ == '__main__':
    run_migration()
