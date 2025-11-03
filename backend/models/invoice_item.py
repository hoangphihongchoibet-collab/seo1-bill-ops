"""
Invoice Item model - individual textlinks/services
"""
from database.db import db

class InvoiceItem(db.Model):
    __tablename__ = 'invoice_items'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_group_id = db.Column(db.Integer, db.ForeignKey('invoice_groups.id'), nullable=False, index=True)
    
    # From CSV
    thuong_hieu = db.Column(db.String(120), nullable=False)  # GOOD88, 99OK...
    domain = db.Column(db.String(255), nullable=False)
    site_dich_vu = db.Column(db.String(255), nullable=True)  # For Content/Backlink/Entity
    muc_dich = db.Column(db.String(120), nullable=False)  # Gia hạn, Text mới
    ngay_len_text = db.Column(db.Date, nullable=True)
    ngay_het_han = db.Column(db.Date, nullable=True)
    nguyen_gia = db.Column(db.Float, nullable=False)
    chiet_khau = db.Column(db.Float, nullable=False)
    thanh_tien = db.Column(db.Float, nullable=False)
    
    # Relationships
    group = db.relationship('InvoiceGroup', back_populates='items')
    
    def to_dict(self):
        """Convert item to dictionary"""
        return {
            'id': self.id,
            'invoice_group_id': self.invoice_group_id,
            'thuong_hieu': self.thuong_hieu,
            'domain': self.domain,
            'site_dich_vu': self.site_dich_vu,
            'muc_dich': self.muc_dich,
            'ngay_len_text': self.ngay_len_text.isoformat() if self.ngay_len_text else None,
            'ngay_het_han': self.ngay_het_han.isoformat() if self.ngay_het_han else None,
            'nguyen_gia': self.nguyen_gia,
            'chiet_khau': self.chiet_khau,
            'thanh_tien': self.thanh_tien
        }
    
    def __repr__(self):
        return f'<InvoiceItem {self.thuong_hieu} - {self.domain}>'