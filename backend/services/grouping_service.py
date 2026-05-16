"""
Grouping Service - Group items by brand classification
"""
from collections import defaultdict
from utils.helpers import calculate_discount_percentage
from utils.constants import BRAND_CODE_OVERRIDES
from services.exchange_rate_service import get_exchange_rate_service

class GroupingService:
    """Group CSV items by brand classification"""

    def __init__(self, items, brand_mappings):
        self.items = self._apply_brand_overrides(items)
        # Use uppercase keys for case-insensitive lookup
        self.brand_mappings = {m.classification_code.upper(): m.group_name for m in brand_mappings}

    @staticmethod
    def _apply_brand_overrides(items):
        """Force phan_loai_brand for known brands (e.g. GMNC → MT8570)."""
        overrides = {k.upper(): v for k, v in BRAND_CODE_OVERRIDES.items()}
        for item in items:
            thuong_hieu = (item.get('thuong_hieu') or '').strip().upper()
            if thuong_hieu in overrides:
                item['phan_loai_brand'] = overrides[thuong_hieu]
        return items
    
    def group_by_classification(self):
        """
        Group items by brand classification
        Returns: dict with classification_code as key
        """
        grouped = defaultdict(list)

        for item in self.items:
            classification = item.get('phan_loai_brand')
            if classification:
                # Normalize to uppercase for consistent grouping
                classification_upper = classification.upper()
                grouped[classification_upper].append(item)

        return dict(grouped)
    
    def calculate_group_totals(self, items):
        """Calculate totals for a group of items"""
        total_price = sum(item.get('nguyen_gia', 0) for item in items)
        total_discount = sum(item.get('chiet_khau', 0) for item in items)

        # IMPORTANT: Calculate total_amount from formula, not from CSV
        # to avoid rounding errors accumulation
        total_amount = total_price - total_discount

        count = len(items)

        discount_percentage = calculate_discount_percentage(total_discount, total_price)

        return {
            'count': count,
            'total_price': total_price,
            'total_discount': total_discount,
            'total_amount': total_amount,
            'discount_percentage': discount_percentage
        }
    
    def prepare_groups_data(self):
        """
        Prepare complete groups data with totals
        Returns: list of groups with items and totals
        """
        grouped = self.group_by_classification()
        groups_data = []
        
        for classification, items in grouped.items():
            group_name = self.brand_mappings.get(classification, classification)
            totals = self.calculate_group_totals(items)
            
            groups_data.append({
                'classification_code': classification,
                'group_name': group_name,
                'items': items,
                'totals': totals
            })
        
        # Sort by group name
        groups_data.sort(key=lambda x: x['group_name'])
        
        return groups_data
    
    def get_all_domains(self):
        """Get all unique domains from items"""
        domains = []
        for item in self.items:
            domain = item.get('domain')
            if domain and domain not in domains:
                domains.append(domain)
        return domains
    
    def get_total_amount(self):
        """Calculate total amount across all items"""
        # Calculate from formula: nguyen_gia - chiet_khau
        total_price = sum(item.get('nguyen_gia', 0) for item in self.items)
        total_discount = sum(item.get('chiet_khau', 0) for item in self.items)
        total = total_price - total_discount

        print(f"[Grouping Service] Total calculated: {total_price} - {total_discount} = {total}")
        print(f"[Grouping Service] Number of items: {len(self.items)}")
        return total

    def get_currency_info(self):
        """Get currency information from items"""
        if not self.items:
            return None

        # Get from first item
        first_item = self.items[0]
        don_vi_tien_te = first_item.get('don_vi_tien_te', 'USDT')
        ty_gia = first_item.get('ty_gia', 0)

        return {
            'don_vi_tien_te': don_vi_tien_te,
            'ty_gia': ty_gia
        }

    def calculate_total_with_conversion(self, use_api_rate=True):
        """
        Calculate total in both original currency and converted
        If currency is USDT: Calculate VND total and USDT total

        Args:
            use_api_rate: If True, fetch real-time rate from API. If False or API fails, use CSV rate
        """
        currency_info = self.get_currency_info()
        if not currency_info:
            return {
                'total_original': 0,
                'total_vnd': 0,
                'total_usdt': 0,
                'currency': 'USDT',
                'exchange_rate': 0
            }

        don_vi_tien_te = currency_info['don_vi_tien_te']
        csv_ty_gia = currency_info['ty_gia']

        # Calculate total in original currency
        total_original = self.get_total_amount()

        # Get exchange rate service
        exchange_service = get_exchange_rate_service()

        # Determine which exchange rate to use
        if use_api_rate:
            print(f"[Grouping Service] Fetching real-time exchange rate...")
            api_rate = exchange_service.get_usdt_to_vnd()
            ty_gia = api_rate
            print(f"[Grouping Service] Using API rate: {ty_gia} (CSV rate: {csv_ty_gia})")
        else:
            ty_gia = csv_ty_gia
            print(f"[Grouping Service] Using CSV rate: {ty_gia}")

        # If API rate failed (0 or None), fallback to CSV rate
        if not ty_gia or ty_gia <= 0:
            ty_gia = csv_ty_gia
            print(f"[Grouping Service] API rate invalid, using CSV rate: {ty_gia}")

        # Calculate conversions
        if don_vi_tien_te.upper() == 'USDT':
            # Original is USDT
            total_usdt = total_original
            total_vnd = exchange_service.calculate_usdt_to_vnd(total_usdt, ty_gia)
        elif don_vi_tien_te.upper() in ['VND', 'VNĐ']:
            # Original is VND
            total_vnd = total_original
            total_usdt = exchange_service.calculate_vnd_to_usdt(total_vnd, ty_gia)
        else:
            # USD or other - treat as USDT
            total_usdt = total_original
            total_vnd = exchange_service.calculate_usdt_to_vnd(total_usdt, ty_gia)

        print(f"[Grouping Service] Currency conversion:")
        print(f"  - Currency: {don_vi_tien_te}")
        print(f"  - Exchange rate used: {ty_gia}")
        print(f"  - CSV exchange rate: {csv_ty_gia}")
        print(f"  - Total original: {total_original}")
        print(f"  - Total VND: {total_vnd}")
        print(f"  - Total USDT: {total_usdt}")

        return {
            'total_original': total_original,
            'total_vnd': total_vnd,
            'total_usdt': total_usdt,
            'currency': don_vi_tien_te,
            'exchange_rate': ty_gia
        }