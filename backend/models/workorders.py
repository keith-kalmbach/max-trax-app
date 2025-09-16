from datetime import datetime
from database import db

class WorkOrder(db.Model):
    __tablename__ = 'workorders'

    job_id = db.Column(db.String(50), primary_key=True)
    description = db.Column(db.Text, nullable=True)
    scheduled_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.Enum('Planned', 'In Progress', 'Completed', name='workorder_status'), nullable=False, default='Planned')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    transactions = db.relationship('Transaction', backref='work_order', lazy=True)

    def __repr__(self):
        return f'<WorkOrder {self.job_id}>'

    def to_dict(self):
        return {
            'job_id': self.job_id,
            'description': self.description,
            'scheduled_date': self.scheduled_date.isoformat() if self.scheduled_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
