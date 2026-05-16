"""
Test Payment Parser
"""
from services.payment_parser import PaymentParser

def test_payment_parser():
    """Test various payment information formats"""

    test_cases = [
        # Crypto wallet - BEP20
        {
            'input': 'USDT - BEP20 - 0x4877889ad8150b5e680a4a597f803c98a7e6c0d1',
            'expected_type': 'crypto',
            'expected_network': 'BEP20'
        },
        # Crypto wallet - TRC20
        {
            'input': 'USDT TRC20: TYDzsYUEpvnYmQk4zGP9sWWcTEd2MiAtW6',
            'expected_type': 'crypto',
            'expected_network': 'TRC20'
        },
        # Just wallet address
        {
            'input': '0x4877889ad8150b5e680a4a597f803c98a7e6c0d1',
            'expected_type': 'crypto',
            'expected_network': None
        },
        # Vietnamese bank
        {
            'input': 'Ngân hàng Techcombank\nSTK: 19036220999018\nChủ TK: Nguyễn Văn A',
            'expected_type': 'bank',
            'expected_bank': 'Techcombank'
        },
        # Bank with short format
        {
            'input': 'VCB - 1234567890 - Trần Thị B',
            'expected_type': 'bank',
            'expected_bank': 'VCB'
        },
        # Mixed format
        {
            'input': 'Vietcombank\nSố tài khoản: 0123456789\nTên: Lê Văn C',
            'expected_type': 'bank',
            'expected_bank': 'Vietcombank'
        },
        # Just account number
        {
            'input': '19036220999018',
            'expected_type': 'bank',
            'expected_bank': None
        },
        # Reversed format (user's example)
        {
            'input': 'Ngân hàng: HOANG VAN BA\nSố TK: ACB\nChủ TK: 0123481129',
            'expected_type': 'bank',
            'expected_bank': 'ACB',
            'expected_account': '0123481129',
            'expected_holder': 'HOANG VAN BA'
        }
    ]

    print("=" * 80)
    print("TESTING PAYMENT PARSER")
    print("=" * 80)

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n[Test Case {i}]")
        print(f"Input: {test_case['input'][:60]}...")

        parser = PaymentParser(test_case['input'])
        result = parser.parse()

        print(f"\nParsed Data:")
        print(f"  Payment Type: {result['payment_type']}")
        print(f"  Network: {result['network']}")
        print(f"  Wallet Address: {result['wallet_address']}")
        print(f"  Bank Name: {result['bank_name']}")
        print(f"  Account Number: {result['account_number']}")
        print(f"  Account Holder: {result['account_holder']}")

        print(f"\nFormatted Display:")
        print(f"  {parser.get_formatted_display()}")

        print(f"\nStandardized Type:")
        print(f"  {parser.get_payment_wallet_type()}")

        # Validation
        success = True
        if test_case.get('expected_type') and result['payment_type'] != test_case['expected_type']:
            print(f"  ❌ Type mismatch: expected {test_case['expected_type']}, got {result['payment_type']}")
            success = False

        if test_case.get('expected_network') and result['network'] != test_case['expected_network']:
            print(f"  ❌ Network mismatch: expected {test_case['expected_network']}, got {result['network']}")
            success = False

        if test_case.get('expected_bank') and result['bank_name'] != test_case['expected_bank']:
            print(f"  ❌ Bank mismatch: expected {test_case['expected_bank']}, got {result['bank_name']}")
            success = False

        if test_case.get('expected_account') and result['account_number'] != test_case['expected_account']:
            print(f"  ❌ Account mismatch: expected {test_case['expected_account']}, got {result['account_number']}")
            success = False

        if test_case.get('expected_holder') and result['account_holder'] != test_case['expected_holder']:
            print(f"  ❌ Holder mismatch: expected {test_case['expected_holder']}, got {result['account_holder']}")
            success = False

        if success:
            print("  ✅ Test passed!")

        print("-" * 80)

if __name__ == '__main__':
    test_payment_parser()
