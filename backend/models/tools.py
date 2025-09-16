from datetime import datetime
from database import db

class Tool(db.Model):
    __tablename__ = 'tools'
    
    id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.String(9), unique=True, nullable=False, index=True)  # 9-digit: 4-location + 5-tool
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=False)
    manufacturer = db.Column(db.String(100), nullable=True)
    model = db.Column(db.String(100), nullable=True)
    serial_number = db.Column(db.String(100), nullable=True)
    
    # Location data (first 4 digits of tool_id)
    location_code = db.Column(db.String(4), nullable=False, index=True)
    
    # Status tracking
    status = db.Column(db.String(20), nullable=False, default='available')  # available, checked_out, maintenance, expired, retired
    quality_control_status = db.Column(db.String(20), nullable=False, default='serviceable')  # serviceable, unserviceable, limited_use
    
    # Calibration requirements
    requires_calibration = db.Column(db.Boolean, default=False)
    calibration_interval_days = db.Column(db.Integer, nullable=True)  # Days between calibrations
    
    # Physical properties
    condition = db.Column(db.String(20), default='good')  # excellent, good, fair, poor
    value = db.Column(db.Numeric(10, 2), nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_inventory_date = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    calibrations = db.relationship('Calibration', backref='tool', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='tool', lazy=True)
    kit_tools = db.relationship('KitTool', backref='tool', lazy=True)
    
    def __repr__(self):
        return f'<Tool {self.tool_id}: {self.name}>'
    
    @property
    def location_prefix(self):
        """Extract location code from tool_id (first 4 digits)"""
        return self.tool_id[:4] if self.tool_id else None
    
    @property
    def tool_number(self):
        """Extract tool number from tool_id (last 5 digits)"""
        return self.tool_id[4:] if self.tool_id and len(self.tool_id) >= 5 else None
    
    @property
    def current_calibration(self):
        """Get the most recent calibration record"""
        from models.calibration import Calibration
        return Calibration.query.filter_by(tool_id=self.id, is_current=True).first()
    
    @property
    def is_calibration_expired(self):
        """Check if tool calibration is expired"""
        if not self.requires_calibration:
            return False
        
        current_cal = self.current_calibration
        if not current_cal:
            return True
        
        return current_cal.is_expired
    
    @property
    def is_available_for_checkout(self):
        """Check if tool is available for checkout"""
        return (
            self.status == 'available' and 
            self.quality_control_status in ['serviceable', 'limited_use'] and
            not self.is_calibration_expired
        )
    
    def to_dict(self):
        return {
            'id': self.id,
            'tool_id': self.tool_id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'manufacturer': self.manufacturer,
            'model': self.model,
            'serial_number': self.serial_number,
            'location_code': self.location_code,
            'status': self.status,
            'quality_control_status': self.quality_control_status,
            'requires_calibration': self.requires_calibration,
            'calibration_interval_days': self.calibration_interval_days,
            'condition': self.condition,
            'value': float(self.value) if self.value else None,
            'is_calibration_expired': self.is_calibration_expired,
            'is_available_for_checkout': self.is_available_for_checkout,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_inventory_date': self.last_inventory_date.isoformat() if self.last_inventory_date else None
        }
