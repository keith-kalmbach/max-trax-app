from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta

db = SQLAlchemy()

class Calibration(db.Model):
    __tablename__ = 'calibrations'
    
    id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.Integer, db.ForeignKey('tools.id'), nullable=False)
    
    # PMEL calibration data
    calibration_date = db.Column(db.DateTime, nullable=False)
    expiration_date = db.Column(db.DateTime, nullable=False)
    next_due_date = db.Column(db.DateTime, nullable=False)
    
    # Calibration details
    calibration_facility = db.Column(db.String(100), nullable=True)  # PMEL facility
    certificate_number = db.Column(db.String(50), nullable=True)
    calibration_standard = db.Column(db.String(100), nullable=True)  # PMEL 00-20-14 reference
    
    # Status and compliance
    status = db.Column(db.String(20), nullable=False, default='valid')  # valid, expired, overdue, pending
    compliance_status = db.Column(db.String(20), nullable=False, default='compliant')  # compliant, non_compliant, pending_review
    is_current = db.Column(db.Boolean, default=True)  # Only one current calibration per tool
    
    # Technical data
    accuracy = db.Column(db.String(50), nullable=True)
    measurement_range = db.Column(db.String(100), nullable=True)
    environmental_conditions = db.Column(db.Text, nullable=True)
    
    # Administrative
    technician_edipi = db.Column(db.String(10), nullable=True)  # Who performed calibration
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Calibration {self.id}: Tool {self.tool_id} - {self.status}>'
    
    @property
    def is_expired(self):
        """Check if calibration is expired"""
        return datetime.utcnow() > self.expiration_date
    
    @property
    def is_due_soon(self, days_ahead=30):
        """Check if calibration is due within specified days"""
        return datetime.utcnow() + timedelta(days=days_ahead) >= self.expiration_date
    
    @property
    def days_until_expiration(self):
        """Calculate days until expiration (negative if expired)"""
        delta = self.expiration_date - datetime.utcnow()
        return delta.days
    
    @property
    def is_pmel_compliant(self):
        """Check PMEL 00-20-14 compliance"""
        return (
            self.compliance_status == 'compliant' and
            not self.is_expired and
            self.status == 'valid'
        )
    
    def to_dict(self):
        return {
            'id': self.id,
            'tool_id': self.tool_id,
            'calibration_date': self.calibration_date.isoformat() if self.calibration_date else None,
            'expiration_date': self.expiration_date.isoformat() if self.expiration_date else None,
            'next_due_date': self.next_due_date.isoformat() if self.next_due_date else None,
            'calibration_facility': self.calibration_facility,
            'certificate_number': self.certificate_number,
            'calibration_standard': self.calibration_standard,
            'status': self.status,
            'compliance_status': self.compliance_status,
            'is_current': self.is_current,
            'accuracy': self.accuracy,
            'measurement_range': self.measurement_range,
            'environmental_conditions': self.environmental_conditions,
            'technician_edipi': self.technician_edipi,
            'notes': self.notes,
            'is_expired': self.is_expired,
            'is_due_soon': self.is_due_soon(),
            'days_until_expiration': self.days_until_expiration,
            'is_pmel_compliant': self.is_pmel_compliant,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
