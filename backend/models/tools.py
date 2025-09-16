from datetime import datetime
from database import db

class Tool(db.Model):
    __tablename__ = 'tools'

    # TC-Next: use business key as primary key
    tool_id = db.Column(db.String(50), primary_key=True)

    # Core fields
    description = db.Column(db.Text, nullable=True)
    storage_location = db.Column(db.String(100), nullable=True)

    # Status as constrained enum
    status = db.Column(
        db.Enum('Available', 'Checked Out', 'Unserviceable', name='tool_status'),
        nullable=False,
        default='Available'
    )
    serviceability = db.Column(db.Boolean, nullable=False, default=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    calibrations = db.relationship('Calibration', backref='tool', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='tool', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Tool {self.tool_id}>'

    def to_dict(self):
        return {
            'tool_id': self.tool_id,
            'description': self.description,
            'storage_location': self.storage_location,
            'status': self.status,
            'serviceability': self.serviceability,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
