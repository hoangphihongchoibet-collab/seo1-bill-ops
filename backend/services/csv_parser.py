"""
CSV Parser Service
"""
import pandas as pd
from utils.helpers import parse_date, clean_string, parse_discount_input
from utils.constants import CSV_COLUMNS

class CSVParser:
    """Parse and extract data from CSV files"""
    
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.errors = []
        self.warnings = []
    
    def parse(self):
        """Parse CSV file"""
        try:
            # Read CSV - skip first row, use second row as header
            self.df = pd.read_csv(self.file_path, skiprows=1)
            
            # Clean column names
            self.df.columns = self.df.columns.str.strip()
            
            # Remove empty rows
            self.df = self.df.dropna(how='all')
            
            # Filter rows with valid STT
            self.df = self.df[self.df['STT'].notna()]

            # Remove rows where STT is not a number (summary rows)
            self.df = self.df[pd.to_numeric(self.df['STT'], errors='coerce').notna()]

            # Remove summary/total rows (where STT exists but other fields are empty)
            # Only keep rows with domain
            if 'DOMAIN' in self.df.columns:
                self.df = self.df[self.df['DOMAIN'].notna() & (self.df['DOMAIN'] != '')]
            
            return True
        except Exception as e:
            self.errors.append(f"Lỗi đọc file CSV: {str(e)}")
            return False
    
    def extract_data(self):
        """Extract structured data from CSV"""
        if self.df is None or len(self.df) == 0:
            self.errors.append("Không có dữ liệu trong file CSV")
            return None

        extracted_items = []

        for idx, row in self.df.iterrows():
            try:
                # Parse nguyen_gia first (needed for discount calculation)
                nguyen_gia = self._parse_float(row.get(CSV_COLUMNS['NGUYEN_GIA'], 0))

                # Parse discount input (supports multiple formats: "10%", 0.1, 100)
                chiet_khau_input = row.get(CSV_COLUMNS['CHIET_KHAU'])
                chiet_khau = parse_discount_input(chiet_khau_input, nguyen_gia)

                item = {
                    'nguoi_de_xuat': clean_string(row.get(CSV_COLUMNS['NGUOI_DE_XUAT'], '')),
                    'loai_dich_vu': clean_string(row.get(CSV_COLUMNS['LOAI_DICH_VU'], '')),
                    'thuong_hieu': clean_string(row.get(CSV_COLUMNS['THUONG_HIEU'], '')),
                    'phan_loai_brand': clean_string(row.get(CSV_COLUMNS['PHAN_LOAI_BRAND'], '')),
                    'domain': clean_string(row.get(CSV_COLUMNS['DOMAIN'], '')),
                    'site_dich_vu': clean_string(row.get(CSV_COLUMNS['SITE_DICH_VU'], '')),
                    'muc_dich': clean_string(row.get(CSV_COLUMNS['MUC_DICH'], '')),
                    'ngay_len_text': parse_date(row.get(CSV_COLUMNS['NGAY_LEN_TEXT'])),
                    'ngay_het_han': parse_date(row.get(CSV_COLUMNS['NGAY_HET_HAN'])),
                    'nguyen_gia': nguyen_gia,
                    'chiet_khau': chiet_khau,  # Now supports: "10%", 0.1, or 100
                    'thanh_tien': self._parse_float(row.get(CSV_COLUMNS['THANH_TIEN'], 0)),
                    'don_vi_tien_te': clean_string(row.get(CSV_COLUMNS['DON_VI_TIEN_TE'], '')),
                    'ty_gia': self._parse_float(row.get(CSV_COLUMNS['TY_GIA'], 0)),
                    'thanh_tien_vnd': self._parse_float(row.get(CSV_COLUMNS['THANH_TIEN_VND'], 0)),
                    'link_bao_gia': clean_string(row.get(CSV_COLUMNS['LINK_BAO_GIA'], '')),
                    'link_hoan_thanh': clean_string(row.get(CSV_COLUMNS['LINK_HOAN_THANH'], '')),
                    'thong_tin_thanh_toan': clean_string(row.get(CSV_COLUMNS['THONG_TIN_THANH_TOAN'], ''))
                }

                extracted_items.append(item)

            except Exception as e:
                self.errors.append(f"Lỗi xử lý dòng {idx + 3}: {str(e)}")

        return extracted_items
    
    def _parse_float(self, value):
        """Parse float value from CSV"""
        if pd.isna(value):
            return 0.0
        
        try:
            # Remove commas and quotes
            if isinstance(value, str):
                value = value.replace(',', '').replace('"', '').strip()
            return float(value)
        except:
            return 0.0
    
    def get_unique_values(self, items, field):
        """Get unique values for a field"""
        if not items:
            return []
        
        values = set()
        for item in items:
            val = item.get(field)
            if val:
                values.add(val)
        
        return sorted(list(values))