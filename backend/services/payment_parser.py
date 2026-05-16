"""
Payment Information Parser Service
Automatically identifies and extracts payment information components
"""
import re
from typing import Dict, Optional

class PaymentParser:
    """Parse payment information from various formats"""

    # Common crypto wallet networks
    CRYPTO_NETWORKS = [
        'BEP20', 'TRC20', 'ERC20', 'BTC', 'ETH', 'BSC', 'Polygon', 'Arbitrum'
    ]

    # Common payment types
    PAYMENT_TYPES = {
        'crypto': ['USDT', 'USDC', 'BTC', 'ETH', 'BNB', 'crypto', 'cryptocurrency'],
        'bank': ['ngân hàng', 'bank', 'ACB', 'VCB', 'TCB', 'MB', 'Vietcombank', 'Techcombank',
                 'Sacombank', 'BIDV', 'Agribank', 'VietinBank', 'TPBank', 'VPBank']
    }

    def __init__(self, payment_text: str):
        self.raw_text = payment_text.strip() if payment_text else ''
        self.parsed_data = {
            'payment_type': None,  # 'crypto' or 'bank'
            'wallet_address': None,
            'network': None,
            'bank_name': None,
            'account_number': None,
            'account_holder': None,
            'raw_text': self.raw_text
        }

    def parse(self) -> Dict[str, Optional[str]]:
        """Main parsing method"""
        if not self.raw_text:
            return self.parsed_data

        # Determine payment type first
        self._identify_payment_type()

        if self.parsed_data['payment_type'] == 'crypto':
            self._parse_crypto_payment()
        elif self.parsed_data['payment_type'] == 'bank':
            self._parse_bank_payment()
        else:
            # If can't determine, try to extract any identifiable info
            self._parse_generic()

        return self.parsed_data

    def _identify_payment_type(self):
        """Identify whether payment is crypto or bank transfer"""
        text_lower = self.raw_text.lower()

        # Check for crypto keywords
        crypto_score = 0
        for keyword in self.PAYMENT_TYPES['crypto']:
            if keyword.lower() in text_lower:
                crypto_score += 1

        for network in self.CRYPTO_NETWORKS:
            if network.lower() in text_lower:
                crypto_score += 2  # Network is strong indicator

        # Check for bank keywords
        bank_score = 0
        for keyword in self.PAYMENT_TYPES['bank']:
            if keyword.lower() in text_lower:
                bank_score += 1

        # Check for account number patterns (common in Vietnam)
        if re.search(r'\b\d{8,16}\b', self.raw_text):
            bank_score += 1

        # Determine type based on scores
        if crypto_score > bank_score:
            self.parsed_data['payment_type'] = 'crypto'
        elif bank_score > crypto_score:
            self.parsed_data['payment_type'] = 'bank'

    def _parse_crypto_payment(self):
        """Parse cryptocurrency payment information"""
        text = self.raw_text

        # Extract network
        for network in self.CRYPTO_NETWORKS:
            if network.lower() in text.lower():
                self.parsed_data['network'] = network
                break

        # Extract wallet address (typical crypto address patterns)
        # Common patterns:
        # - 0x followed by 40 hex characters (Ethereum-like)
        # - T followed by 33 alphanumeric (Tron TRC20)
        # - bc1 or 1 or 3 followed by alphanumeric (Bitcoin)

        # ERC20/BEP20 pattern (0x...)
        eth_match = re.search(r'0x[a-fA-F0-9]{40}', text)
        if eth_match:
            self.parsed_data['wallet_address'] = eth_match.group(0)
            return

        # TRC20 pattern (T...)
        tron_match = re.search(r'T[A-Za-z0-9]{33}', text)
        if tron_match:
            self.parsed_data['wallet_address'] = tron_match.group(0)
            return

        # Bitcoin pattern
        btc_match = re.search(r'\b(bc1|[13])[a-zA-Z0-9]{25,62}\b', text)
        if btc_match:
            self.parsed_data['wallet_address'] = btc_match.group(0)
            return

        # Fallback: Look for any long alphanumeric string (30+ chars)
        generic_address = re.search(r'\b[a-zA-Z0-9]{30,}\b', text)
        if generic_address:
            self.parsed_data['wallet_address'] = generic_address.group(0)

    def _parse_bank_payment(self):
        """Parse bank transfer payment information - CONTENT-BASED"""
        text = self.raw_text
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        # Check if it's a single-line format with dashes: "Value1 - Value2 - Value3"
        if len(lines) == 1 and ' - ' in text:
            self._parse_bank_single_line_dashed(text)
        else:
            # Parse by analyzing CONTENT of each line, not labels
            # This handles all formats including "reversed" ones
            self._parse_bank_by_lines(lines)

    def _parse_bank_single_line_dashed(self, text):
        """Parse bank info from single line format: 'Value1 - Value2 - Value3'"""
        parts = [p.strip() for p in text.split(' - ')]

        if len(parts) < 3:
            # Not enough parts, fall back to line-by-line
            return

        # We have 3+ parts. Identify each by content type:
        # - Account number: 8-16 digits
        # - Bank name: Known bank or short text (1-2 words)
        # - Person name: 2-6 words with capitals

        identified = {'bank': None, 'account': None, 'holder': None}

        for part in parts[:3]:  # Only consider first 3 parts
            # Check if it's an account number
            if re.match(r'^\d{8,16}$', part):
                identified['account'] = part
                continue

            # Check if it's a bank name (known bank or 1-2 words)
            is_bank = False
            for bank in self.PAYMENT_TYPES['bank']:
                if bank.lower() in part.lower() or part.lower() == bank.lower():
                    is_bank = True
                    identified['bank'] = part
                    break

            if is_bank:
                continue

            # Check if it looks like a person name
            if re.match(r'^[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][A-Za-zÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+$', part):
                words = part.split()
                if len(words) >= 2:
                    identified['holder'] = part

        # Assign identified values
        if identified['bank']:
            self.parsed_data['bank_name'] = identified['bank']
        if identified['account']:
            self.parsed_data['account_number'] = identified['account']
        if identified['holder']:
            self.parsed_data['account_holder'] = identified['holder']

    def _parse_bank_structured(self):
        """Parse bank info using structured patterns (labels)"""
        text = self.raw_text

        # First, detect if format is reversed
        # Reversed format has patterns like:
        # - "Số TK: ACB" (bank code in account number field)
        # - "Chủ TK: 0123456" (digits in holder field)
        # - "Ngân hàng: HOANG VAN BA" (full name in bank field)

        is_reversed = self._detect_reversed_format()

        if is_reversed:
            self._parse_bank_reversed()
        else:
            self._parse_bank_normal()

    def _detect_reversed_format(self):
        """Detect if the payment info format is reversed"""
        text = self.raw_text

        # Check for "Số TK: <short text like ACB>" (bank in account field)
        stk_match = re.search(r'(?:stk|số tk|số tài khoản)[\s:]+([A-Za-z]{2,10})(?:\n|$)', text, re.IGNORECASE)
        if stk_match:
            value = stk_match.group(1).strip()
            # Check if this looks like a bank code (short, in our bank list)
            for bank in self.PAYMENT_TYPES['bank']:
                if bank.lower() == value.lower():
                    return True

        # Check for "Chủ TK: <digits>" (account number in holder field)
        holder_match = re.search(r'(?:chủ tk|chủ tài khoản)[\s:]+(\d{8,16})', text, re.IGNORECASE)
        if holder_match:
            return True

        # Check for "Ngân hàng: <FULL NAME>" (person name in bank field)
        bank_match = re.search(r'(?:ngân hàng|bank)[\s:]+([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][A-Za-zÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+)', text, re.IGNORECASE)
        if bank_match:
            value = bank_match.group(1).strip()
            # If it has 3+ words, likely a person name not a bank
            if len(value.split()) >= 3:
                return True

        return False

    def _parse_bank_reversed(self):
        """Parse bank info when format is reversed"""
        text = self.raw_text

        # In reversed format:
        # "Ngân hàng: X" -> X is account holder
        # "Số TK: Y" -> Y is bank name
        # "Chủ TK: Z" -> Z is account number

        # Extract account holder from bank field
        holder_match = re.search(r'(?:ngân hàng|bank)[\s:]+([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][A-Za-zÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+?)(?:\n|$)', text, re.IGNORECASE)
        if holder_match:
            self.parsed_data['account_holder'] = holder_match.group(1).strip()

        # Extract bank name from account number field
        bank_match = re.search(r'(?:stk|số tk|số tài khoản)[\s:]+([A-Za-z0-9\s]+?)(?:\n|$)', text, re.IGNORECASE)
        if bank_match:
            self.parsed_data['bank_name'] = bank_match.group(1).strip()

        # Extract account number from holder field
        acc_match = re.search(r'(?:chủ tk|chủ tài khoản|tên|name|holder)[\s:]+(\d{8,16})', text, re.IGNORECASE)
        if acc_match:
            self.parsed_data['account_number'] = acc_match.group(1)

    def _parse_bank_normal(self):
        """Parse bank info when format is normal"""
        text = self.raw_text

        # Extract bank name with label
        bank_patterns = [
            r'(?:ngân hàng|bank)[\s:]+([A-Za-z0-9\s]+?)(?:\n|$)',  # "Ngân hàng: ACB"
        ]

        for pattern in bank_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                potential_bank = match.group(1).strip()
                # Check if it's actually a bank name (not a number)
                if not potential_bank.isdigit() and len(potential_bank) <= 20:
                    # Check if it's a known bank
                    for bank in self.PAYMENT_TYPES['bank']:
                        if bank.lower() in potential_bank.lower():
                            self.parsed_data['bank_name'] = potential_bank
                            break
                    if not self.parsed_data['bank_name']:
                        # It might still be a valid bank name even if not in our list
                        if len(potential_bank.split()) <= 3:
                            self.parsed_data['bank_name'] = potential_bank
                if self.parsed_data['bank_name']:
                    break

        # Extract account number with label
        acc_patterns = [
            r'(?:stk|số tài khoản|account number|account|tk|số tk)[\s:]+(\d{8,16})',  # "STK: 123456"
        ]

        for pattern in acc_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                self.parsed_data['account_number'] = match.group(1)
                break

        # Extract account holder name with label
        name_patterns = [
            r'(?:chủ tk|chủ tài khoản|tên|name|holder)[\s:]+([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][A-Za-zÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+?)(?:\n|$)',
        ]

        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                potential_name = match.group(1).strip()
                # Must have at least 2 words and not be a known bank
                words = potential_name.split()
                if len(words) >= 2:
                    is_bank = any(bank.lower() in potential_name.lower() for bank in self.PAYMENT_TYPES['bank'])
                    if not is_bank:
                        self.parsed_data['account_holder'] = potential_name
                        break

    def _parse_bank_by_lines(self, lines):
        """Parse bank info by analyzing each line separately - CONTENT-BASED not label-based"""
        if len(lines) < 1:
            return

        # Parse based on CONTENT, not labels
        # Rules:
        # 1. If it's a Vietnamese bank name -> bank_name
        # 2. If it's 8-16 digits -> account_number
        # 3. If it's a person name (2-3+ words) -> account_holder

        for line in lines:
            # Extract the value (everything after the first colon if exists)
            if ':' in line:
                # Split on first colon only
                parts = line.split(':', 1)
                value = parts[1].strip()
            else:
                value = line.strip()

            if not value:
                continue

            # Check 1: Is it an account number? (8-16 digits)
            if re.match(r'^\d{8,16}$', value):
                if not self.parsed_data['account_number']:
                    self.parsed_data['account_number'] = value
                continue

            # Check 2: Is it a Vietnamese bank name?
            is_bank = False
            for bank in self.PAYMENT_TYPES['bank']:
                if bank.lower() in value.lower() or value.lower() == bank.lower():
                    is_bank = True
                    if not self.parsed_data['bank_name']:
                        self.parsed_data['bank_name'] = value
                    break

            if is_bank:
                continue

            # Check 3: Is it a person's name? (starts with capital, 2+ words, alphabetic)
            if re.match(r'^[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ][A-Za-zÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ\s]+$', value):
                words = value.split()
                if len(words) >= 2 and len(words) <= 6:  # Typical person name has 2-6 words
                    if not self.parsed_data['account_holder']:
                        self.parsed_data['account_holder'] = value
                    continue

    def _parse_generic(self):
        """Generic parsing when type cannot be determined"""
        # Try to extract any structured information

        # Check if it looks like a wallet address
        long_string = re.search(r'\b[a-zA-Z0-9]{30,}\b', self.raw_text)
        if long_string:
            self.parsed_data['wallet_address'] = long_string.group(0)
            self.parsed_data['payment_type'] = 'crypto'

        # Check if it looks like an account number
        account_num = re.search(r'\b\d{8,16}\b', self.raw_text)
        if account_num:
            self.parsed_data['account_number'] = account_num.group(0)
            self.parsed_data['payment_type'] = 'bank'

    def get_formatted_display(self) -> str:
        """Get formatted display string for UI"""
        if self.parsed_data['payment_type'] == 'crypto':
            parts = []
            if self.parsed_data['network']:
                parts.append(f"Mạng: {self.parsed_data['network']}")
            if self.parsed_data['wallet_address']:
                # Truncate long addresses for display
                addr = self.parsed_data['wallet_address']
                if len(addr) > 20:
                    addr = f"{addr[:10]}...{addr[-10:]}"
                parts.append(f"Địa chỉ ví: {addr}")
            return " | ".join(parts) if parts else self.raw_text

        elif self.parsed_data['payment_type'] == 'bank':
            parts = []
            if self.parsed_data['bank_name']:
                parts.append(f"NH: {self.parsed_data['bank_name']}")
            if self.parsed_data['account_number']:
                parts.append(f"STK: {self.parsed_data['account_number']}")
            if self.parsed_data['account_holder']:
                parts.append(f"Tên: {self.parsed_data['account_holder']}")
            return " | ".join(parts) if parts else self.raw_text

        return self.raw_text

    def get_payment_wallet_type(self) -> str:
        """Get standardized payment wallet type for database"""
        if self.parsed_data['payment_type'] == 'crypto':
            network = self.parsed_data['network']
            if network:
                return f"USDT - {network}"
            return "USDT - BEP20"  # Default
        elif self.parsed_data['payment_type'] == 'bank':
            return "Ngân hàng VN"
        return "USDT - BEP20"  # Default fallback


def parse_payment_info(payment_text: str) -> Dict[str, Optional[str]]:
    """
    Convenience function to parse payment information

    Args:
        payment_text: Raw payment information text

    Returns:
        Dictionary with parsed payment components
    """
    parser = PaymentParser(payment_text)
    return parser.parse()
