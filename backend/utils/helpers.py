"""
Helper functions
"""
from datetime import datetime
from dateutil.relativedelta import relativedelta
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
    Calculate time period between two dates
    Returns string like "1 tháng", "2 tháng", "Vĩnh Viễn"
    Accepts: date objects, datetime objects, or date strings
    """
    if not end_date:
        return "Vĩnh Viễn"

    if not start_date:
        return "Vĩnh Viễn"

    # Parse dates if they are strings
    if isinstance(start_date, str):
        start_date = parse_date(start_date)
    if isinstance(end_date, str):
        end_date = parse_date(end_date)

    # Check if parsing was successful
    if not start_date or not end_date:
        return "Vĩnh Viễn"

    # Calculate difference
    delta = relativedelta(end_date, start_date)

    # Calculate total months
    total_months = delta.years * 12 + delta.months

    if total_months > 0:
        if delta.years > 0:
            return f"{delta.years} năm" + (f" {delta.months} tháng" if delta.months > 0 else "")
        else:
            return f"{total_months} tháng"
    elif delta.days >= 1:
        return f"{delta.days} ngày"
    else:
        return "1 ngày"

def parse_date(date_str):
    """
    Parse date string in various formats
    Supports: DD/MM/YYYY, YYYY-MM-DD
    """
    if not date_str or pd.isna(date_str):
        return None
    
    date_str = str(date_str).strip()
    if not date_str:
        return None
    
    # Try DD/MM/YYYY format
    try:
        return datetime.strptime(date_str, '%d/%m/%Y').date()
    except:
        pass
    
    # Try YYYY-MM-DD format
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date()
    except:
        pass
    
    # Try DD-MM-YYYY format
    try:
        return datetime.strptime(date_str, '%d-%m-%Y').date()
    except:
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

def calculate_discount_percentage(discount, original_price):
    """Calculate discount percentage"""
    if original_price == 0:
        return 0
    return round((discount / original_price) * 100, 1)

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