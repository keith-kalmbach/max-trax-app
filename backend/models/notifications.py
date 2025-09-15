from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Notification content
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(30), nullable=False)  # kit_ready, calibration_due, overdue_return, maintenance_required
    
    # Priority and urgency
    priority = db.Column(db.String(10), nullable=False, default='medium')  # low, medium, high, urgent
    is_urgent = db.Column(db.Boolean, default=False)
    
    # Status tracking
    is_read = db.Column(db.Boolean, default=False)
    is_acknowledged = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime, nullable=True)
    acknowledged_at = db.Column(db.DateTime, nullable=True)
    
    # Related entities
    tool_id = db.Column(db.Integer, db.ForeignKey('tools.id'), nullable=True)
    kit_id = db.Column(db.Integer, db.ForeignKey('kits.id'), nullable=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('workorders.id'), nullable=True)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), nullable=True)
    
    # Delivery settings
    send_email = db.Column(db.Boolean, default=False)
    email_sent = db.Column(db.Boolean, default=False)
    email_sent_at = db.Column(db.DateTime, nullable=True)
    
    # Scheduling
    scheduled_for = db.Column(db.DateTime, nullable=True)  # For future notifications
    expires_at = db.Column(db.DateTime, nullable=True)  # Auto-expire old notifications
    
    # Administrative
    created_by_system = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Notification {self.id}: {self.notification_type} for User {self.user_id}>'
    
    @property
    def is_expired(self):
        """Check if notification has expired"""
        if not self.expires_at:
            return False
        return datetime.utcnow() > self.expires_at
    
    @property
    def age_hours(self):
        """Calculate notification age in hours"""
        delta = datetime.utcnow() - self.created_at
        return delta.total_seconds() / 3600
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.read_at = datetime.utcnow()
    
    def mark_as_acknowledged(self):
        """Mark notification as acknowledged"""
        self.is_acknowledged = True
        self.acknowledged_at = datetime.utcnow()
        if not self.is_read:
            self.mark_as_read()
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'message': self.message,
            'notification_type': self.notification_type,
            'priority': self.priority,
            'is_urgent': self.is_urgent,
            'is_read': self.is_read,
            'is_acknowledged': self.is_acknowledged,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'tool_id': self.tool_id,
            'kit_id': self.kit_id,
            'work_order_id': self.work_order_id,
            'transaction_id': self.transaction_id,
            'send_email': self.send_email,
            'email_sent': self.email_sent,
            'email_sent_at': self.email_sent_at.isoformat() if self.email_sent_at else None,
            'scheduled_for': self.scheduled_for.isoformat() if self.scheduled_for else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'created_by_system': self.created_by_system,
            'is_expired': self.is_expired,
            'age_hours': self.age_hours,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
