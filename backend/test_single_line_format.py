"""
Test Single-Line Dashed Format Payment Parser
"""
from services.payment_parser import PaymentParser

# Test case: Single-line dashed format
payment_input = "HOANG VAN BA - 0123481129 - ACB"

print("=" * 80)
print("TEST SINGLE-LINE DASHED FORMAT PARSER")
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

# Expected output
print("\n[Expected Output]")
print("Payment Type: bank")
print("Bank Name: ACB")
print("Account Number: 0123481129")
print("Account Holder: HOANG VAN BA")

# Verify
print("\n[Verification]")
success = True
if parsed['payment_type'] != 'bank':
    print(f"❌ Payment type mismatch: expected 'bank', got '{parsed['payment_type']}'")
    success = False
if parsed['bank_name'] != 'ACB':
    print(f"❌ Bank name mismatch: expected 'ACB', got '{parsed['bank_name']}'")
    success = False
if parsed['account_number'] != '0123481129':
    print(f"❌ Account number mismatch: expected '0123481129', got '{parsed['account_number']}'")
    success = False
if parsed['account_holder'] != 'HOANG VAN BA':
    print(f"❌ Account holder mismatch: expected 'HOANG VAN BA', got '{parsed['account_holder']}'")
    success = False

if success:
    print("✅ All fields parsed correctly!")

# Test invoice generation
print("\n" + "=" * 80)
print("TEST INVOICE GENERATION")
print("=" * 80)

from services.invoice_generator import InvoiceGenerator

# Mock groups data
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
    currency_info={'currency': 'VND', 'total_vnd': 900, 'total_usdt': 0},
    parsed_payment=parsed
)

invoice_text = generator.generate()

print("\n[Generated Invoice - Payment Section]")
print("=" * 80)
# Extract payment section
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

# Verify expected output format
print("\n[Expected Payment Section]")
print("Thông tin thanh toán")
print("Ngân hàng: ACB")
print("Số TK: 0123481129")
print("Chủ TK: HOANG VAN BA")

print("\n✅ Test completed!")
