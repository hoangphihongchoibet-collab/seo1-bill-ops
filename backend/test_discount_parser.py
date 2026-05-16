"""
Test script for discount parsing functionality
Tests parse_discount_input() with various input formats
"""
from utils.helpers import parse_discount_input, calculate_discount_percentage

def test_parse_discount_input():
    """Test parse_discount_input function with various formats"""
    print("=" * 60)
    print("TESTING: parse_discount_input()")
    print("=" * 60)

    test_cases = [
        # (discount_input, original_price, expected_result, description)
        ("10%", 1000, 100.0, "String percentage: '10%'"),
        ("15.5%", 2000, 310.0, "String percentage with decimal: '15.5%'"),
        ("5%", 500, 25.0, "String percentage: '5%'"),
        (0.1, 1000, 100.0, "Decimal percentage: 0.1 (10%)"),
        (0.155, 2000, 310.0, "Decimal percentage: 0.155 (15.5%)"),
        (0.05, 500, 25.0, "Decimal percentage: 0.05 (5%)"),
        (100, 1000, 100.0, "Absolute value: 100"),
        (310, 2000, 310.0, "Absolute value: 310"),
        (25, 500, 25.0, "Absolute value: 25"),
        (None, 1000, 0.0, "None input"),
        ("", 1000, 0.0, "Empty string"),
        ("abc%", 1000, 0.0, "Invalid string"),
        (0, 1000, 0.0, "Zero discount"),
        (1.5, 1000, 1.5, "Value > 1 but decimal treated as absolute (1.5 units)"),
    ]

    passed = 0
    failed = 0

    for discount_input, original_price, expected, description in test_cases:
        result = parse_discount_input(discount_input, original_price)
        status = "✅ PASS" if result == expected else "❌ FAIL"

        if result == expected:
            passed += 1
        else:
            failed += 1

        print(f"\n{status} | {description}")
        print(f"  Input: {repr(discount_input)}, Price: {original_price}")
        print(f"  Expected: {expected}, Got: {result}")

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0

def test_calculate_discount_percentage():
    """Test calculate_discount_percentage function"""
    print("\n" + "=" * 60)
    print("TESTING: calculate_discount_percentage()")
    print("=" * 60)

    test_cases = [
        # (discount_amount, original_price, expected_result, description)
        (100, 1000, 10.0, "10% discount"),
        (310, 2000, 15.5, "15.5% discount"),
        (25, 500, 5.0, "5% discount"),
        (0, 1000, 0, "No discount"),
        (100, 0, 0, "Zero price (edge case)"),
        (155, 1000, 15.5, "15.5% discount"),
    ]

    passed = 0
    failed = 0

    for discount_amount, original_price, expected, description in test_cases:
        result = calculate_discount_percentage(discount_amount, original_price)
        status = "✅ PASS" if result == expected else "❌ FAIL"

        if result == expected:
            passed += 1
        else:
            failed += 1

        print(f"\n{status} | {description}")
        print(f"  Amount: {discount_amount}, Price: {original_price}")
        print(f"  Expected: {expected}%, Got: {result}%")

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0

def test_end_to_end():
    """Test complete flow: parse input → calculate percentage"""
    print("\n" + "=" * 60)
    print("TESTING: End-to-End Flow")
    print("=" * 60)

    test_cases = [
        # (discount_input, original_price, expected_amount, expected_pct, description)
        ("10%", 1000, 100.0, 10.0, "User inputs '10%'"),
        (0.1, 1000, 100.0, 10.0, "User inputs 0.1 (as 10%)"),
        (100, 1000, 100.0, 10.0, "User inputs 100 (absolute)"),
        ("15.5%", 2000, 310.0, 15.5, "User inputs '15.5%'"),
        (0.155, 2000, 310.0, 15.5, "User inputs 0.155 (as 15.5%)"),
        (310, 2000, 310.0, 15.5, "User inputs 310 (absolute)"),
    ]

    passed = 0
    failed = 0

    for discount_input, original_price, expected_amount, expected_pct, description in test_cases:
        # Step 1: Parse input
        amount = parse_discount_input(discount_input, original_price)

        # Step 2: Calculate percentage
        pct = calculate_discount_percentage(amount, original_price)

        # Check both results
        amount_ok = amount == expected_amount
        pct_ok = pct == expected_pct
        status = "✅ PASS" if (amount_ok and pct_ok) else "❌ FAIL"

        if amount_ok and pct_ok:
            passed += 1
        else:
            failed += 1

        print(f"\n{status} | {description}")
        print(f"  Input: {repr(discount_input)}, Price: {original_price}")
        print(f"  Parse Result: {amount} (expected: {expected_amount})")
        print(f"  Percentage: {pct}% (expected: {expected_pct}%)")

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0

if __name__ == "__main__":
    print("\n🧪 DISCOUNT PARSING TESTS\n")

    # Run all tests
    test1_passed = test_parse_discount_input()
    test2_passed = test_calculate_discount_percentage()
    test3_passed = test_end_to_end()

    # Final summary
    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)
    print(f"parse_discount_input():         {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"calculate_discount_percentage(): {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    print(f"End-to-End Flow:                {'✅ PASSED' if test3_passed else '❌ FAILED'}")
    print("=" * 60)

    if test1_passed and test2_passed and test3_passed:
        print("\n🎉 ALL TESTS PASSED! Implementation is working correctly.\n")
    else:
        print("\n⚠️  SOME TESTS FAILED! Please review the implementation.\n")
