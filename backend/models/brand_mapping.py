"""
Brand Mapping model
"""
from datetime import datetime
from database.db import db

class BrandMapping(db.Model):
    __tablename__ = 'brand_mappings'
    
    id = db.Column(db.Integer, primary_key=True)
    classification_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    group_name = db.Column(db.String(120), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    created_by = db.relationship('User', back_populates='created_mappings')
    
    def to_dict(self):
        """Convert mapping to dictionary"""
        return {
            'id': self.id,
            'classification_code': self.classification_code,
            'group_name': self.group_name,
            'is_active': self.is_active,
            'created_by_user_id': self.created_by_user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<BrandMapping {self.classification_code} -> {self.group_name}>'