"""
Activity Log model - Track all user activities for debugging and auditing
"""
from datetime import datetime
from database.db import db

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)  # Nullable for anonymous users
    action = db.Column(db.String(100), nullable=False, index=True)  # upload_csv, create_invoice, etc.
    status = db.Column(db.String(20), nullable=False, index=True)  # success, error, warning
    resource_type = db.Column(db.String(50), nullable=True)  # invoice, brand_mapping, etc.
    resource_id = db.Column(db.Integer, nullable=True)  # ID of created/modified resource

    # Request details
    ip_address = db.Column(db.String(50), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)

    # File details (for uploads)
    filename = db.Column(db.String(255), nullable=True)
    file_size = db.Column(db.Integer, nullable=True)  # bytes

    # Processing details
    items_count = db.Column(db.Integer, nullable=True)  # Number of items processed
    total_amount = db.Column(db.Float, nullable=True)  # Total amount in invoice
    currency = db.Column(db.String(10), nullable=True)

    # Error details
    error_message = db.Column(db.Text, nullable=True)
    error_type = db.Column(db.String(100), nullable=True)

    # Additional metadata (JSON)
    extra_metadata = db.Column(db.JSON, nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Relationships
    user = db.relationship('User', backref='activity_logs')

    def to_dict(self):
        """Convert log to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'status': self.status,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'filename': self.filename,
            'file_size': self.file_size,
            'items_count': self.items_count,
            'total_amount': self.total_amount,
            'currency': self.currency,
            'error_message': self.error_message,
            'error_type': self.error_type,
            'metadata': self.extra_metadata,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<ActivityLog {self.id}: {self.action} - {self.status}>'

# Helper function to create log entries
def create_activity_log(
    action,
    status='success',
    user_id=None,
    resource_type=None,
    resource_id=None,
    filename=None,
    file_size=None,
    items_count=None,
    total_amount=None,
    currency=None,
    error_message=None,
    error_type=None,
    metadata=None,
    ip_address=None,
    user_agent=None
):
    """
    Helper function to create activity log entry

    Args:
        action: Action performed (e.g., 'upload_csv', 'create_invoice')
        status: 'success', 'error', 'warning'
        user_id: User ID (optional)
        resource_type: Type of resource (e.g., 'invoice', 'brand_mapping')
        resource_id: ID of created/modified resource
        filename: Uploaded filename
        file_size: File size in bytes
        items_count: Number of items processed
        total_amount: Total amount
        currency: Currency code
        error_message: Error message if status='error'
        error_type: Type of error
        metadata: Additional metadata (dict)
        ip_address: Client IP address
        user_agent: User agent string
    """
    log = ActivityLog(
        user_id=user_id,
        action=action,
        status=status,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=ip_address,
        user_agent=user_agent,
        filename=filename,
        file_size=file_size,
        items_count=items_count,
        total_amount=total_amount,
        currency=currency,
        error_message=error_message,
        error_type=error_type,
        metadata=metadata
    )

    db.session.add(log)
    db.session.commit()

    return log
