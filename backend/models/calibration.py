from datetime import datetime
from database import db

class Calibration(db.Model):
    __tablename__ = 'calibrations'

    calibration_id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.String(50), db.ForeignKey('tools.tool_id'), nullable=False)

    calibration_date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    calibration_type = db.Column(db.Enum('Full', 'Limit', name='calibration_type'), nullable=False)
    accuracy_percent = db.Column(db.Numeric(5, 2), nullable=True)
    valid_range = db.Column(db.String(100), nullable=True)
    technician = db.Column(db.String(100), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Calibration {self.calibration_id}: Tool {self.tool_id}>'

    def to_dict(self):
        return {
            'calibration_id': self.calibration_id,
            'tool_id': self.tool_id,
            'calibration_date': self.calibration_date.isoformat() if self.calibration_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'calibration_type': self.calibration_type,
            'accuracy_percent': float(self.accuracy_percent) if self.accuracy_percent is not None else None,
            'valid_range': self.valid_range,
            'technician': self.technician,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
