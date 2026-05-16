"""
Invoice model
"""
from datetime import datetime
from database.db import db

class Invoice(db.Model):
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # From CSV
    nguoi_de_xuat = db.Column(db.String(120), nullable=False)
    loai_dich_vu = db.Column(db.String(120), nullable=False)  # Textlink, Guest Post, Entity
    
    # User input
    link_nghiem_thu = db.Column(db.Text, nullable=True)
    nghiem_thu_type = db.Column(db.String(50), nullable=False, default='Nghiệm thu trước')
    link_bao_gia = db.Column(db.Text, nullable=True)
    payment_wallet_type = db.Column(db.String(120), nullable=False)  # USDT - BEP20, Ngân hàng VN
    payment_address = db.Column(db.Text, nullable=False)

    # Parsed payment details (optional, for better display)
    payment_network = db.Column(db.String(50), nullable=True)  # BEP20, TRC20, etc.
    payment_wallet_address = db.Column(db.Text, nullable=True)  # Crypto wallet address
    payment_bank_name = db.Column(db.String(120), nullable=True)  # Bank name
    payment_account_number = db.Column(db.String(50), nullable=True)  # Bank account number
    payment_account_holder = db.Column(db.String(200), nullable=True)  # Account holder name
    
    # Calculated
    total_amount = db.Column(db.Float, nullable=False)  # Total in original currency
    currency = db.Column(db.String(10), nullable=True, index=True)  # USDT, VND, USD
    exchange_rate = db.Column(db.Float, nullable=True)  # Rate at creation time (1 USDT = X VND)
    total_vnd = db.Column(db.Float, nullable=True)  # Total converted to VND
    total_usdt = db.Column(db.Float, nullable=True)  # Total converted to USDT
    invoice_text = db.Column(db.Text, nullable=False)  # Generated output
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', back_populates='invoices')
    groups = db.relationship('InvoiceGroup', back_populates='invoice', cascade='all, delete-orphan')
    
    def to_dict(self, include_text=False):
        """Convert invoice to dictionary"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.username if self.user else None,
            'nguoi_de_xuat': self.nguoi_de_xuat,
            'loai_dich_vu': self.loai_dich_vu,
            'link_nghiem_thu': self.link_nghiem_thu,
            'nghiem_thu_type': self.nghiem_thu_type,
            'link_bao_gia': self.link_bao_gia,
            'payment_wallet_type': self.payment_wallet_type,
            'payment_address': self.payment_address,
            'total_amount': self.total_amount,
            'currency': self.currency,
            'exchange_rate': self.exchange_rate,
            'total_vnd': self.total_vnd,
            'total_usdt': self.total_usdt,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        
        if include_text:
            data['invoice_text'] = self.invoice_text
            data['groups'] = [group.to_dict(include_items=True) for group in self.groups]
        
        return data
    
    def __repr__(self):
        return f'<Invoice {self.id} - {self.nguoi_de_xuat} - {self.loai_dich_vu}>'