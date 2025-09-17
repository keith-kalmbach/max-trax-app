from datetime import datetime
from database import db

class Kit(db.Model):
    __tablename__ = 'kits'
    
    id = db.Column(db.Integer, primary_key=True)
    kit_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Kit status and type
    status = db.Column(db.String(20), nullable=False, default='draft')  # draft, ready, checked_out, returned, archived
    kit_type = db.Column(db.String(30), nullable=False, default='work_order')  # work_order, maintenance, inspection, custom

    # Align with tool schema status fields
    # Mirrors Tool.status values: available, checked_out, maintenance, expired, retired
    availability_status = db.Column(db.String(20), nullable=False, default='available')
    
    # Assignment and scheduling
    work_order_id = db.Column(db.Integer, db.ForeignKey('workorders.id', name='fk_kit_workorder'), nullable=True)
    assigned_to_edipi = db.Column(db.String(10), nullable=True)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Dates
    prepared_date = db.Column(db.DateTime, nullable=True)
    checkout_date = db.Column(db.DateTime, nullable=True)
    expected_return_date = db.Column(db.DateTime, nullable=True)
    actual_return_date = db.Column(db.DateTime, nullable=True)
    
    # Location
    location_code = db.Column(db.String(4), nullable=True)
    storage_location = db.Column(db.String(100), nullable=True)
    
    # Administrative
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    kit_tools = db.relationship('KitTool', backref='kit', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Kit {self.kit_number}: {self.name}>'
    
    @property
    def total_tools(self):
        """Get total number of tools in kit"""
        return len(self.kit_tools)
    
    @property
    def available_tools_count(self):
        """Count tools that are available for checkout"""
        return sum(1 for kt in self.kit_tools if kt.tool.is_available_for_checkout)
    
    @property
    def is_complete(self):
        """Check if all tools in kit are available"""
        return self.available_tools_count == self.total_tools
    
    @property
    def missing_tools(self):
        """Get list of tools that are not available"""
        return [kt for kt in self.kit_tools if not kt.tool.is_available_for_checkout]
    
    @property
    def expired_tools(self):
        """Get list of tools with expired calibration"""
        return [kt for kt in self.kit_tools if kt.tool.is_calibration_expired]
    
    def to_dict(self):
        return {
            'id': self.id,
            'kit_number': self.kit_number,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'kit_type': self.kit_type,
            'availability_status': self.availability_status,
            'quality_control_status': self.quality_control_status,
            'condition': self.condition,
            'work_order_id': self.work_order_id,
            'assigned_to_edipi': self.assigned_to_edipi,
            'created_by_id': self.created_by_id,
            'prepared_date': self.prepared_date.isoformat() if self.prepared_date else None,
            'checkout_date': self.checkout_date.isoformat() if self.checkout_date else None,
            'expected_return_date': self.expected_return_date.isoformat() if self.expected_return_date else None,
            'actual_return_date': self.actual_return_date.isoformat() if self.actual_return_date else None,
            'location_code': self.location_code,
            'storage_location': self.storage_location,
            'notes': self.notes,
            'total_tools': self.total_tools,
            'available_tools_count': self.available_tools_count,
            'is_complete': self.is_complete,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class KitTool(db.Model):
    __tablename__ = 'kit_tools'
    
    id = db.Column(db.Integer, primary_key=True)
    kit_id = db.Column(db.Integer, db.ForeignKey('kits.id'), nullable=False)
    tool_id = db.Column(db.Integer, db.ForeignKey('tools.id'), nullable=False)
    
    # Tool requirements in kit
    quantity_required = db.Column(db.Integer, nullable=False, default=1)
    is_critical = db.Column(db.Boolean, default=False)  # Kit cannot be used without this tool
    notes = db.Column(db.Text, nullable=True)
    
    # Status tracking
    status = db.Column(db.String(20), nullable=False, default='pending')  # pending, available, unavailable, substituted
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint to prevent duplicate tool assignments
    __table_args__ = (db.UniqueConstraint('kit_id', 'tool_id', name='unique_kit_tool'),)
    
    def __repr__(self):
        return f'<KitTool Kit:{self.kit_id} Tool:{self.tool_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'kit_id': self.kit_id,
            'tool_id': self.tool_id,
            'quantity_required': self.quantity_required,
            'is_critical': self.is_critical,
            'notes': self.notes,
            'status': self.status,
            'date_added': self.date_added.isoformat() if self.date_added else None
        }
