"""
Migration: Re-parse payment info for existing invoices

This script will:
1. Find all existing invoices
2. Re-parse their payment_address using PaymentParser
3. Update parsed fields in database
4. Regenerate invoice_text with corrected payment display

Usage:
    python migrations/reparse_existing_invoices.py
"""

from database.db import db
from app import create_app
from models.invoice import Invoice
from services.payment_parser import PaymentParser
from services.invoice_generator import InvoiceGenerator
from services.grouping_service import GroupingService

def reparse_invoices():
    app = create_app()

    with app.app_context():
        # Get all invoices
        invoices = Invoice.query.all()

        print(f"Found {len(invoices)} invoices to reparse")

        updated_count = 0

        for invoice in invoices:
            try:
                # Parse payment information
                parser = PaymentParser(invoice.payment_address)
                parsed = parser.parse()

                # Update parsed fields
                invoice.payment_network = parsed.get('network')
                invoice.payment_wallet_address = parsed.get('wallet_address')
                invoice.payment_bank_name = parsed.get('bank_name')
                invoice.payment_account_number = parsed.get('account_number')
                invoice.payment_account_holder = parsed.get('account_holder')

                # Update payment_wallet_type if needed
                if parsed.get('payment_type'):
                    invoice.payment_wallet_type = parser.get_payment_wallet_type()

                # Regenerate invoice text with parsed payment data
                # First, get the groups data
                groups_data = []
                for group in invoice.groups:
                    items = []
                    for item in group.items:
                        items.append({
                            'thuong_hieu': item.thuong_hieu,
                            'domain': item.domain,
                            'site_dich_vu': item.site_dich_vu,
                            'muc_dich': item.muc_dich,
                            'ngay_len_text': item.ngay_len_text.strftime('%Y-%m-%d') if item.ngay_len_text else None,
                            'ngay_het_han': item.ngay_het_han.strftime('%Y-%m-%d') if item.ngay_het_han else None,
                            'nguyen_gia': item.nguyen_gia,
                            'chiet_khau': item.chiet_khau,
                            'thanh_tien': item.thanh_tien
                        })

                    groups_data.append({
                        'classification_code': group.classification_code,
                        'group_name': group.group_name,
                        'totals': {
                            'count': group.textlink_count,
                            'total_price': group.total_price,
                            'total_discount': group.total_discount,
                            'total_amount': group.total_amount,
                            'discount_percentage': group.discount_percentage
                        },
                        'items': items
                    })

                # Get domains
                domains = []
                for group in invoice.groups:
                    for item in group.items:
                        if item.domain and item.domain not in domains:
                            domains.append(item.domain)

                # Regenerate invoice text
                currency_info = {
                    'currency': 'USDT',  # Default, might not be accurate
                    'total_vnd': 0,
                    'total_usdt': invoice.total_amount,
                    'total_original': invoice.total_amount
                }

                generator = InvoiceGenerator(
                    nguoi_de_xuat=invoice.nguoi_de_xuat,
                    loai_dich_vu=invoice.loai_dich_vu,
                    groups_data=groups_data,
                    link_nghiem_thu=invoice.link_nghiem_thu or '',
                    nghiem_thu_type=invoice.nghiem_thu_type,
                    link_bao_gia=invoice.link_bao_gia or '',
                    payment_wallet_type=invoice.payment_wallet_type,
                    payment_address=invoice.payment_address,
                    domains=domains,
                    currency_info=currency_info,
                    parsed_payment=parsed
                )

                invoice.invoice_text = generator.generate()

                updated_count += 1
                print(f"✅ Updated invoice {invoice.id}")

            except Exception as e:
                print(f"❌ Error updating invoice {invoice.id}: {str(e)}")

        # Commit all changes
        db.session.commit()

        print(f"\n✅ Successfully updated {updated_count}/{len(invoices)} invoices")

if __name__ == '__main__':
    reparse_invoices()
