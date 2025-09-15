from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class WorkOrder(db.Model):
    __tablename__ = 'workorders'
    
    id = db.Column(db.Integer, primary_key=True)
    work_order_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Scheduling
    scheduled_date = db.Column(db.DateTime, nullable=True)
    start_date = db.Column(db.DateTime, nullable=True)
    completion_date = db.Column(db.DateTime, nullable=True)
    estimated_duration_hours = db.Column(db.Integer, nullable=True)
    
    # Assignment
    assigned_to_edipi = db.Column(db.String(10), nullable=True)  # Primary technician
    supervisor_edipi = db.Column(db.String(10), nullable=True)
    location_code = db.Column(db.String(4), nullable=True)
    
    # Status and priority
    status = db.Column(db.String(20), nullable=False, default='planned')  # planned, in_progress, completed, cancelled, on_hold
    priority = db.Column(db.String(10), nullable=False, default='medium')  # low, medium, high, urgent
    
    # Kit requirements
    requires_kit = db.Column(db.Boolean, default=False)
    kit_prepared = db.Column(db.Boolean, default=False)
    kit_id = db.Column(db.Integer, db.ForeignKey('kits.id'), nullable=True)
    
    # Administrative
    created_by_edipi = db.Column(db.String(10), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='work_order', lazy=True)
    kit = db.relationship('Kit', backref='work_order', uselist=False)
    
    def __repr__(self):
        return f'<WorkOrder {self.work_order_number}: {self.title}>'
    
    @property
    def is_overdue(self):
        """Check if work order is overdue"""
        if not self.scheduled_date or self.status in ['completed', 'cancelled']:
            return False
        
        return datetime.utcnow() > self.scheduled_date and self.status != 'completed'
    
    @property
    def days_until_scheduled(self):
        """Calculate days until scheduled date (negative if overdue)"""
        if not self.scheduled_date:
            return None
        
        delta = self.scheduled_date - datetime.utcnow()
        return delta.days
    
    @property
    def is_ready_to_start(self):
        """Check if work order is ready to start"""
        if self.requires_kit and not self.kit_prepared:
            return False
        
        return self.status == 'planned'
    
    def to_dict(self):
        return {
            'id': self.id,
            'work_order_number': self.work_order_number,
            'title': self.title,
            'description': self.description,
            'scheduled_date': self.scheduled_date.isoformat() if self.scheduled_date else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'completion_date': self.completion_date.isoformat() if self.completion_date else None,
            'estimated_duration_hours': self.estimated_duration_hours,
            'assigned_to_edipi': self.assigned_to_edipi,
            'supervisor_edipi': self.supervisor_edipi,
            'location_code': self.location_code,
            'status': self.status,
            'priority': self.priority,
            'requires_kit': self.requires_kit,
            'kit_prepared': self.kit_prepared,
            'kit_id': self.kit_id,
            'created_by_edipi': self.created_by_edipi,
            'notes': self.notes,
            'is_overdue': self.is_overdue,
            'days_until_scheduled': self.days_until_scheduled,
            'is_ready_to_start': self.is_ready_to_start,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
