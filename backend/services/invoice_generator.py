"""
Invoice Generator Service - Generate formatted invoice text
"""
from utils.helpers import format_currency, calculate_time_period, format_muc_dich, round_half_up

class InvoiceGenerator:
    """Generate invoice text output"""

    def __init__(self, nguoi_de_xuat, loai_dich_vu, groups_data,
                 link_nghiem_thu, nghiem_thu_type, link_bao_gia,
                 payment_wallet_type, payment_address, domains, currency_info=None,
                 parsed_payment=None):
        self.nguoi_de_xuat = nguoi_de_xuat
        self.loai_dich_vu = loai_dich_vu
        self.groups_data = groups_data
        self.link_nghiem_thu = link_nghiem_thu
        self.nghiem_thu_type = nghiem_thu_type
        self.link_bao_gia = link_bao_gia
        self.payment_wallet_type = payment_wallet_type
        self.payment_address = payment_address
        self.domains = domains
        self.currency_info = currency_info or {}
        self.parsed_payment = parsed_payment or {}

        # Detect payment method type
        self.payment_method = self._detect_payment_method()

    def _detect_payment_method(self):
        """
        Detect payment method from payment_address format
        Returns: 'crypto' or 'bank'
        """
        if not self.payment_address:
            return 'unknown'

        payment_upper = self.payment_address.upper()

        # Crypto indicators
        crypto_keywords = ['USDT', 'USD', 'BEP20', 'TRC20', 'ERC20', '0X', 'BTC', 'ETH']
        if any(keyword in payment_upper for keyword in crypto_keywords):
            return 'crypto'

        # Bank format can be:
        # "015156688 - Nguyen Thi Hai - VIB" OR
        # "Vietinbank - Nguyễn Bá Huy - 0981477888"
        parts = self.payment_address.split(' - ')
        if len(parts) >= 3:
            # Check if any part is all digits (account number)
            has_account_number = any(part.strip().replace(' ', '').isdigit() for part in parts)
            if has_account_number:
                return 'bank'

        return 'unknown'
    
    def generate(self):
        """Generate complete invoice text"""
        lines = []
        
        # Header
        lines.append(self._generate_header())
        lines.append("=============")
        
        # Groups
        for group in self.groups_data:
            lines.append(self._generate_group_section(group))
            lines.append("=======")
        
        # Links
        links_section = self._generate_links_section()
        if links_section:
            lines.append(links_section)
            lines.append("=======")

        # Total with currency conversion - matching standard format
        total = sum(g['totals']['total_amount'] for g in self.groups_data)
        currency = self.currency_info.get('currency', 'USDT')
        total_vnd = self.currency_info.get('total_vnd', 0)
        total_usdt = self.currency_info.get('total_usdt', 0)
        exchange_rate = self.currency_info.get('exchange_rate', 0)

        # Get current date for exchange rate display
        from datetime import datetime
        today = datetime.now().strftime('%d/%m/%Y')

        # Logic for displaying exchange rate:
        # - Crypto payment + CSV is VND → Show conversion VND → USDT
        # - Crypto payment + CSV is USDT → NO conversion (already in USDT)
        # - Bank payment → NO conversion (always VND)

        if self.payment_method == 'crypto':
            if currency.upper() in ['VND', 'VNĐ']:
                # CSV is in VND, need to convert to USDT for crypto payment
                lines.append(f"Tổng thành tiền: {format_currency(round_half_up(total_vnd), decimals=0)} VND")
                if exchange_rate > 0:
                    lines.append(f"Tỉ giá ngày {today}: 1 USDT = {format_currency(round_half_up(exchange_rate), decimals=0)} VND")
                    lines.append(f"Tổng phiếu thanh toán đã chuyển đổi: {format_currency(round_half_up(total_usdt), decimals=0)} USDT (Đã làm tròn)")
                lines.append("=======")
                lines.append(f"Tổng phiếu thanh toán: {format_currency(round_half_up(total_usdt), decimals=0)} USDT")
            elif currency.upper() in ['USDT', 'USD']:
                # CSV is already in USDT/USD - NO conversion needed
                lines.append(f"Tổng phiếu thanh toán: {format_currency(round_half_up(total_usdt), decimals=0)} USDT")
            else:
                # Fallback for other currencies
                lines.append(f"Tổng phiếu thanh toán: {format_currency(round_half_up(total), decimals=0)} {currency}")
        else:
            # Bank payment (VND) - no exchange rate conversion
            if currency.upper() in ['VND', 'VNĐ']:
                lines.append(f"Tổng phiếu thanh toán: {format_currency(round_half_up(total_vnd), decimals=0)} VND")
            else:
                # Fallback
                lines.append(f"Tổng phiếu thanh toán: {format_currency(round_half_up(total), decimals=0)} {currency}")

        lines.append("=======")

        # Payment info
        lines.append(self._generate_payment_section())
        lines.append("=============")

        # Xin bill
        lines.append(self._generate_websites_section())
        
        return '\n'.join(lines)
    
    def _generate_header(self):
        """Generate header line"""
        loai_dv_upper = self.loai_dich_vu.upper()
        nguoi_de_xuat_upper = self.nguoi_de_xuat.upper()
        return f"[{nguoi_de_xuat_upper}] [SEO 1] THANH TOÁN CHI PHÍ {loai_dv_upper}"
    
    def _generate_group_section(self, group):
        """Generate section for each brand group"""
        lines = []
        # Display logic: If group_name starts with "BC" or "AC", show the code
        # Otherwise, show the group_name (e.g., NS → Brands-Martech-S, DTS → Pub-S-Đè-F)
        group_name = group['group_name']
        if group_name.startswith('BC') or group_name.startswith('AC'):
            display_name = group_name  # Show code (BC123115, AC183423)
        else:
            display_name = group_name  # Show name (Brands-Martech-S, Pub-S-Đè-F)

        lines.append(f"Brand: {display_name}")
        lines.append("")
        
        # Get first item for muc_dich and time calculation
        first_item = group['items'][0] if group['items'] else {}
        
        # 1. Hạng mục
        lines.append(f"1. Hạng mục: {self.loai_dich_vu}")
        
        # 2. Mục đích
        muc_dich = first_item.get('muc_dich', '')
        muc_dich_text = format_muc_dich(muc_dich, self.loai_dich_vu)
        lines.append(f"2. Mục đích: {muc_dich_text}")
        
        # 3. Số lượng
        count = group['totals']['count']
        loai_dv_lower = self.loai_dich_vu.lower()

        # For Content/Backlink/Entity: show count + site_dich_vu
        if loai_dv_lower in ['content', 'backlink', 'entity']:
            # Collect site_dich_vu from items in this group
            site_dich_vu_list = []
            for item in group['items']:
                site_dv = item.get('site_dich_vu', '')
                if site_dv and site_dv not in site_dich_vu_list:
                    site_dich_vu_list.append(site_dv)

            if site_dich_vu_list:
                # Show count + site_dich_vu names
                site_names = ', '.join(site_dich_vu_list)
                lines.append(f"3. Số lượng: {count} {site_names}")
            else:
                # Fallback to count if no site_dich_vu
                lines.append(f"3. Số lượng: {count} gói")
        else:
            # For Textlink/GuestPost: show count with label
            if loai_dv_lower == 'content':
                quantity_label = 'bài viết'
            elif loai_dv_lower == 'backlink':
                quantity_label = 'gói'
            else:
                quantity_label = loai_dv_lower

            lines.append(f"3. Số lượng: {count} {quantity_label}")
        
        # 4. Thời gian
        start_date = first_item.get('ngay_len_text')
        end_date = first_item.get('ngay_het_han')
        time_period = calculate_time_period(start_date, end_date)
        lines.append(f"4. Thời gian: {time_period}")
        
        # 5. Số tiền thanh toán
        totals = group['totals']
        discount_pct = totals['discount_percentage']
        currency = self.currency_info.get('currency', 'USDT')

        lines.append("5. Số tiền thanh toán:")
        # Brand costs: show with 2 decimal places, no rounding
        lines.append(f"- Tổng nguyên giá: {format_currency(totals['total_price'], decimals=2)} {currency}")

        # Format discount percentage
        if discount_pct > 0:
            lines.append(f"- Tổng CK ({discount_pct}%): {format_currency(totals['total_discount'], decimals=2)} {currency}")
        else:
            lines.append(f"- Tổng CK (0%): {format_currency(totals['total_discount'], decimals=2)} {currency}")

        lines.append(f"- Thành tiền: {format_currency(totals['total_amount'], decimals=2)} {currency}")
        
        return '\n'.join(lines)
    
    def _generate_links_section(self):
        """Generate links section"""
        lines = []

        # Link nghiệm thu - always show even if empty
        link_nghiem_thu_text = self.link_nghiem_thu if self.link_nghiem_thu else "(chưa có)"
        lines.append(f"Link nghiệm thu ({self.nghiem_thu_type}): {link_nghiem_thu_text}")

        # File báo giá
        if self.link_bao_gia:
            lines.append(f"File báo giá: {self.link_bao_gia}")

        return '\n'.join(lines) if lines else ""
    
    def _generate_payment_section(self):
        """Generate payment information section - uses parsed payment data"""
        lines = []
        lines.append("Thông tin thanh toán")

        if not self.payment_address or self.payment_address == 'Chưa cung cấp':
            lines.append("Chưa cung cấp")
            return '\n'.join(lines)

        # Use parsed payment data if available
        payment_type = self.parsed_payment.get('payment_type')

        if payment_type == 'crypto':
            # Use parsed crypto data
            network = self.parsed_payment.get('network')
            wallet_address = self.parsed_payment.get('wallet_address')

            if network and wallet_address:
                lines.append(f"Ví: USDT - {network}")
                lines.append(f"Mã: {wallet_address}")
            elif wallet_address:
                lines.append(f"Ví: USDT")
                lines.append(f"Mã: {wallet_address}")
            else:
                # Fallback to old parsing
                self._generate_payment_section_fallback(lines)

        elif payment_type == 'bank':
            # Use parsed bank data
            bank_name = self.parsed_payment.get('bank_name')
            account_number = self.parsed_payment.get('account_number')
            account_holder = self.parsed_payment.get('account_holder')

            if bank_name:
                lines.append(f"Ngân hàng: {bank_name}")
            if account_number:
                lines.append(f"Số TK: {account_number}")
            if account_holder:
                lines.append(f"Chủ TK: {account_holder}")

            # If missing any critical info, show raw text as fallback
            if not (bank_name or account_number or account_holder):
                lines.append(self.payment_address)

        else:
            # No parsed data available, use fallback
            self._generate_payment_section_fallback(lines)

        return '\n'.join(lines)

    def _generate_payment_section_fallback(self, lines):
        """Fallback method for when parsed data is not available"""
        if self.payment_method == 'crypto':
            # Crypto wallet format: "USDT - BEP20 - 0x48778..."
            parts = self.payment_address.split(' - ')

            if len(parts) >= 3:
                # Format: "USDT - BEP20 - 0x..."
                currency = parts[0].strip()  # "USDT"
                network = parts[1].strip()   # "BEP20"
                wallet_code = parts[2].strip()  # "0x48778..."
                lines.append(f"Ví: {currency} - {network}")
                lines.append(f"Mã: {wallet_code}")
            elif len(parts) == 2:
                # If format is "BEP20 - 0x48778..." (missing USDT)
                wallet_type = parts[0].strip()
                wallet_code = parts[1].strip()
                lines.append(f"Ví: {wallet_type}")
                lines.append(f"Mã: {wallet_code}")
            else:
                # Fallback if format is unexpected
                lines.append(self.payment_address)

        elif self.payment_method == 'bank':
            # Bank format can be:
            # "015156688 - Nguyen Thi Hai - VIB" OR
            # "Vietinbank - Nguyễn Bá Huy - 0981477888"
            parts = self.payment_address.split(' - ')
            if len(parts) >= 3:
                part0 = parts[0].strip()
                part1 = parts[1].strip()
                part2 = parts[2].strip()

                # Detect format: if first part is all digits, it's account number first
                if part0.replace(' ', '').isdigit():
                    # Format: "Account - Name - Bank"
                    account_number = part0
                    account_name = part1
                    bank_name = part2
                else:
                    # Format: "Bank - Name - Account"
                    bank_name = part0
                    account_name = part1
                    account_number = part2

                lines.append(f"Ngân hàng: {bank_name}")
                lines.append(f"Số TK: {account_number}")
                lines.append(f"Chủ TK: {account_name}")
            else:
                # Fallback if format is unexpected
                lines.append(self.payment_address)

        else:
            # Unknown format - show as is
            lines.append(self.payment_address)

    def _generate_websites_section(self):
        """Generate websites list section - always show domains/websites"""
        lines = []
        lines.append("Xin bill")
        lines.append("Websites:")

        for domain in self.domains:
            # Ensure domain has https:// prefix
            if domain and not domain.startswith('http'):
                domain = f"https://{domain}"
            lines.append(domain)

        return '\n'.join(lines)