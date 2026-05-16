"""
Constants used throughout the application
"""

# User roles
ROLE_ADMIN = 'admin'
ROLE_USER = 'user'

# Nghiệm thu types
NGHIEM_THU_TRUOC = 'Nghiệm thu trước'
NGHIEM_THU_SAU = 'Nghiệm thu sau'

# Payment types
PAYMENT_USDT_BEP20 = 'USDT - BEP20'
PAYMENT_BANK_VN = 'Ngân hàng VN'

# Mục đích mapping
MUC_DICH_MAPPING = {
    'Gia hạn': 'Gia hạn textlink',
    'Text mới': 'Thúc đẩy ranking'
}

# Hardcoded brand → classification_code overrides (case-insensitive on thuong_hieu)
BRAND_CODE_OVERRIDES = {
    'GMNC': 'MT8570',
}

# CSV column names
CSV_COLUMNS = {
    'STT': 'STT',
    'NGUOI_DE_XUAT': 'Người đề xuất',
    'LOAI_DICH_VU': 'Loại dịch vụ: (Textlink/GP/Entity...)',
    'THUONG_HIEU': 'Thương hiệu',
    'PHAN_LOAI_BRAND': 'Phân loại Brand',
    'DOMAIN': 'DOMAIN',
    'SITE_DICH_VU': 'Site dịch vụ',
    'MUC_DICH': 'Text mới/Gia hạn',
    'NGAY_LEN_TEXT': 'Ngày lên text',
    'NGAY_HET_HAN': 'Ngày hết hạn',
    'NGUYEN_GIA': 'Giá gốc',
    'CHIET_KHAU': 'Giảm',
    'THANH_TIEN': 'Thanh Toán',
    'DON_VI_TIEN_TE': 'Đơn vị tiền tệ',
    'TY_GIA': 'Tỷ giá',
    'THANH_TIEN_VND': 'Thành tiền (VND)',
    'LINK_BAO_GIA': 'Link File báo giá\n(Nếu có)',
    'LINK_HOAN_THANH': 'Link File hoàn thành của OS (Nếu có)',
    'THONG_TIN_THANH_TOAN': 'THÔNG TIN THANH TOÁN'
}

# Validation messages
VALIDATION_MESSAGES = {
    'MISSING_COLUMNS': 'File CSV thiếu các cột bắt buộc',
    'INVALID_CLASSIFICATION': 'Phân loại Brand không hợp lệ',
    'CALCULATION_MISMATCH': 'Công thức tính không đúng: Thành tiền = Nguyên giá - Chiết khấu',
    'INVALID_NUMBER': 'Giá trị số không hợp lệ',
    'EMPTY_FILE': 'File CSV trống'
}