"""
Invoice Group model - groups by brand classification
"""
from database.db import db

class InvoiceGroup(db.Model):
    __tablename__ = 'invoice_groups'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'), nullable=False, index=True)
    
    classification_code = db.Column(db.String(50), nullable=False)  # NS, DTS, MAX88...
    group_name = db.Column(db.String(120), nullable=False)  # Brands-Martech-S, BC159109...
    
    textlink_count = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    total_discount = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    discount_percentage = db.Column(db.Float, nullable=False)
    
    # Relationships
    invoice = db.relationship('Invoice', back_populates='groups')
    items = db.relationship('InvoiceItem', back_populates='group', cascade='all, delete-orphan')
    
    def to_dict(self, include_items=False):
        """Convert group to dictionary"""
        data = {
            'id': self.id,
            'invoice_id': self.invoice_id,
            'classification_code': self.classification_code,
            'group_name': self.group_name,
            'textlink_count': self.textlink_count,
            'total_price': self.total_price,
            'total_discount': self.total_discount,
            'total_amount': self.total_amount,
            'discount_percentage': self.discount_percentage
        }
        
        if include_items:
            data['items'] = [item.to_dict() for item in self.items]
        
        return data
    
    def __repr__(self):
        return f'<InvoiceGroup {self.group_name} - {self.textlink_count} items>'