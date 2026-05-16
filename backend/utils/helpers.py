"""
Helper functions
"""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import re

def round_half_up(value):
    """
    Round half up (0.5 rounds up to 1)
    Examples:
        2650.5 -> 2651
        2650.4 -> 2650
        2650.6 -> 2651
    """
    return int(Decimal(str(value)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))

def format_currency(amount, decimals=2):
    """
    Format currency with comma separator
    Automatically removes trailing zeros and unnecessary decimal points
    Examples:
        13.50 -> 13.5
        135.00 -> 135
        1234.56 -> 1,234.56
    Args:
        amount: The amount to format
        decimals: Number of decimal places (default 2)
    """
    formatted = f"{amount:,.{decimals}f}"
    # Remove trailing zeros after decimal point
    if '.' in formatted:
        formatted = formatted.rstrip('0').rstrip('.')
    return formatted

def calculate_time_period(start_date, end_date):
    """
    Return date range string like "01/01/2026 - 01/07/2026".
    Falls back to "Vĩnh Viễn" if either date is missing or unparseable.
    Accepts: date objects, datetime objects, or date strings.
    """
    if not start_date or not end_date:
        return "Vĩnh Viễn"

    if isinstance(start_date, str):
        start_date = parse_date(start_date)
    if isinstance(end_date, str):
        end_date = parse_date(end_date)

    if not start_date or not end_date:
        return "Vĩnh Viễn"

    return f"{start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')}"

_DATE_FORMATS = (
    '%Y-%m-%d', '%Y/%m/%d', '%Y.%m.%d',
    '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y',
    '%d/%m/%y', '%d-%m-%y', '%d.%m.%y',
    '%m/%d/%Y',  # US format, lower priority
    '%d %b %Y', '%d-%b-%Y', '%d %B %Y',
    '%b %d %Y', '%b %d, %Y', '%B %d %Y', '%B %d, %Y',
)


def parse_date(date_str):
    """
    Robustly parse a wide range of date strings into a `date`.
    VN-first: ambiguous d/m vs m/d defaults to d/m. Returns None if unparseable.
    Accepts: yyyy-MM-dd, dd/MM/yyyy, dd-MM-yyyy, dd.MM.yyyy, 2-digit years,
    ISO with time (T or space + time), US m/d/yyyy when disambiguated,
    English text months ("30 Dec 2025", "December 30, 2025").
    """
    if date_str is None:
        return None

    if pd.isna(date_str):
        return None

    s = str(date_str).strip()
    if not s:
        return None

    # Already a date/datetime object passed through str()? Strip time portion.
    if 'T' in s:
        s = s.split('T', 1)[0]
    elif ' ' in s and ':' in s:
        s = s.split(' ', 1)[0]

    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue

    # Manual numeric fallback for separators not covered by strptime quirks
    # and to apply VN-default disambiguation for ambiguous d/m vs m/d.
    m = re.match(r'^(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})$', s)
    if m:
        a, b, y = m.groups()
        if len(y) == 2:
            y = ('19' if int(y) >= 70 else '20') + y
        try:
            ai, bi, yi = int(a), int(b), int(y)
            if ai > 12 and bi <= 12:
                return datetime(yi, bi, ai).date()
            if bi > 12 and ai <= 12:
                return datetime(yi, ai, bi).date()
            if ai <= 12 and bi <= 12:
                return datetime(yi, bi, ai).date()  # VN default: d/m
        except ValueError:
            pass

    return None

def clean_string(s):
    """Clean and trim string"""
    if not s:
        return ""
    import pandas as pd
    if pd.isna(s):
        return ""
    return str(s).strip()

def is_valid_domain(domain):
    """Basic domain validation"""
    if not domain:
        return False
    
    pattern = r'^([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
    return bool(re.match(pattern, domain))

def parse_discount_input(discount_input, original_price):
    """
    Parse discount input and convert to absolute discount amount

    Supports multiple input formats:
    - Percentage string: "10%" → converts to 10% of original_price
    - Decimal (0 < x < 1): 0.1 → treats as 10% of original_price
    - Absolute value: 100 → treats as absolute discount amount

    Args:
        discount_input: Discount value in various formats (str, int, float)
        original_price: Original price (needed for percentage calculation)

    Returns:
        float: Absolute discount amount

    Examples:
        parse_discount_input("10%", 1000) → 100.0
        parse_discount_input(0.1, 1000) → 100.0
        parse_discount_input(100, 1000) → 100.0
        parse_discount_input("15.5%", 2000) → 310.0
    """
    if not discount_input:
        return 0.0

    # Case 1: String with % (e.g., "10%", "15.5%")
    if isinstance(discount_input, str) and '%' in discount_input:
        try:
            # Remove % and whitespace, parse as float
            pct = float(discount_input.replace('%', '').strip())
            # Calculate amount: 10% of 1000 = 100
            return (pct / 100) * original_price
        except:
            return 0.0

    # Case 2: Decimal between 0 and 1 (e.g., 0.1, 0.25)
    # Assume: 0.1 = 10%, 0.25 = 25%
    try:
        discount_float = float(discount_input)
        if 0 < discount_float < 1:
            return discount_float * original_price
        # Case 3: Integer or large number (e.g., 100, 250)
        # Assume: This is absolute discount amount
        return discount_float
    except:
        return 0.0

def calculate_discount_percentage(discount_amount, original_price):
    """
    Calculate discount percentage from absolute discount amount

    Args:
        discount_amount: Absolute discount amount
        original_price: Original price

    Returns:
        float: Discount percentage (rounded to 1 decimal place)

    Examples:
        calculate_discount_percentage(100, 1000) → 10.0
        calculate_discount_percentage(155, 1000) → 15.5
    """
    if original_price == 0:
        return 0
    return round((discount_amount / original_price) * 100, 1)

def format_muc_dich(muc_dich, loai_dich_vu):
    """
    Format mục đích based on value and loại dịch vụ
    Auto-logic:
    - content/backlink/entity → Tăng trust cho site
    - guestpost → Thúc đẩy ranking / Tăng Trust
    - textlink → use mapping or original value
    """
    from utils.constants import MUC_DICH_MAPPING

    # Auto-logic based on loai_dich_vu
    loai_dv_lower = loai_dich_vu.lower()

    # For Content, Backlink, Entity → default to "Tăng trust cho site"
    if loai_dv_lower in ['content', 'backlink', 'entity']:
        return 'Tăng trust cho site'
    elif loai_dv_lower == 'guestpost':
        return 'Thúc đẩy ranking / Tăng Trust'

    # For Textlink, use mapping if available
    if muc_dich in MUC_DICH_MAPPING:
        return MUC_DICH_MAPPING[muc_dich]

    # Fallback
    return muc_dich

# Add pandas import
import pandas as pd