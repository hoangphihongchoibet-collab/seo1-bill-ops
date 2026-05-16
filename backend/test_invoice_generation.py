"""
Test Invoice Generation with Parsed Payment
"""
from services.payment_parser import PaymentParser
from services.invoice_generator import InvoiceGenerator

# Test case: Reversed format payment info
payment_input = """Ngân hàng: HOANG VAN BA
Số TK: ACB
Chủ TK: 0123481129"""

print("=" * 80)
print("TEST INVOICE GENERATION WITH PARSED PAYMENT")
print("=" * 80)

print("\n[Input Payment Info]")
print(payment_input)

# Parse payment
parser = PaymentParser(payment_input)
parsed = parser.parse()

print("\n[Parsed Payment Data]")
print(f"Payment Type: {parsed['payment_type']}")
print(f"Bank Name: {parsed['bank_name']}")
print(f"Account Number: {parsed['account_number']}")
print(f"Account Holder: {parsed['account_holder']}")

# Mock groups data for invoice generation
mock_groups = [{
    'classification_code': 'NS',
    'group_name': 'Test Brand',
    'totals': {
        'count': 5,
        'total_price': 1000,
        'total_discount': 100,
        'total_amount': 900,
        'discount_percentage': 10
    },
    'items': [{
        'muc_dich': 'Text mới',
        'ngay_len_text': '2024-01-01',
        'ngay_het_han': '2024-12-31',
        'site_dich_vu': 'Example Site'
    }]
}]

# Generate invoice with parsed payment
generator = InvoiceGenerator(
    nguoi_de_xuat='Test User',
    loai_dich_vu='Textlink',
    groups_data=mock_groups,
    link_nghiem_thu='https://example.com/test',
    nghiem_thu_type='Nghiệm thu trước',
    link_bao_gia='',
    payment_wallet_type='Ngân hàng VN',
    payment_address=payment_input,
    domains=['example.com'],
    currency_info={'currency': 'USDT', 'total_vnd': 0, 'total_usdt': 900},
    parsed_payment=parsed
)

invoice_text = generator.generate()

print("\n[Generated Invoice - Payment Section]")
print("=" * 80)
# Extract just the payment section
lines = invoice_text.split('\n')
payment_start = None
for i, line in enumerate(lines):
    if 'Thông tin thanh toán' in line:
        payment_start = i
        break

if payment_start:
    # Print from payment section to next separator
    for i in range(payment_start, min(payment_start + 10, len(lines))):
        print(lines[i])
        if i > payment_start and '======' in lines[i]:
            break

print("\n✅ Test completed!")
