"""
Validation Service
"""
from utils.constants import VALIDATION_MESSAGES

class CSVValidator:
    """Validate CSV data"""
    
    def __init__(self, items, brand_mappings):
        self.items = items
        self.brand_mappings = {m.classification_code: m.group_name for m in brand_mappings}
        self.errors = []
        self.warnings = []
    
    def validate(self):
        """Run all validations"""
        if not self.items:
            self.errors.append(VALIDATION_MESSAGES['EMPTY_FILE'])
            return False
        
        for idx, item in enumerate(self.items):
            row_num = idx + 1
            
            # Validate required fields
            self._validate_required_fields(item, row_num)
            
            # Validate brand classification
            self._validate_classification(item, row_num)
            
            # Validate calculation
            self._validate_calculation(item, row_num)
            
            # Check warnings
            self._check_warnings(item, row_num)
        
        return len(self.errors) == 0
    
    def _validate_required_fields(self, item, row_num):
        """Validate required fields are not empty"""
        required = ['nguoi_de_xuat', 'loai_dich_vu', 'phan_loai_brand', 'domain']
        
        for field in required:
            if not item.get(field):
                self.errors.append(f"Dòng {row_num}: Thiếu thông tin '{field}'")
    
    def _validate_classification(self, item, row_num):
        """Validate brand classification exists in mappings"""
        classification = item.get('phan_loai_brand')
        
        if classification and classification not in self.brand_mappings:
            self.errors.append(
                f"Dòng {row_num}: Phân loại Brand '{classification}' không tồn tại trong hệ thống"
            )
    
    def _validate_calculation(self, item, row_num):
        """Validate price calculation"""
        nguyen_gia = item.get('nguyen_gia', 0)
        chiet_khau = item.get('chiet_khau', 0)
        thanh_tien = item.get('thanh_tien', 0)
        
        expected = nguyen_gia - chiet_khau
        
        if abs(thanh_tien - expected) > 0.01:
            self.errors.append(
                f"Dòng {row_num}: Sai công thức tính. "
                f"Thành tiền ({thanh_tien}) ≠ Nguyên giá ({nguyen_gia}) - Chiết khấu ({chiet_khau})"
            )
    
    def _check_warnings(self, item, row_num):
        """Check for warnings"""
        # Warning if no link hoàn thành
        if not item.get('link_hoan_thanh'):
            self.warnings.append(f"Dòng {row_num}: Không có link nghiệm thu")
        
        # Warning if no end date
        if not item.get('ngay_het_han'):
            self.warnings.append(f"Dòng {row_num}: Không có ngày hết hạn (sẽ hiển thị 'Vĩnh Viễn')")