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
    
    # Assignment and scheduling
    work_order_id = db.Column(db.Integer, db.ForeignKey('workorders.id', name='fk_kit_workorder'), nullable=True)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to_edipi = db.Column(db.String(10), nullable=True)  # Direct assignment field
    
    # Dates
    prepared_date = db.Column(db.DateTime, nullable=True)
    
    # Location
    location_code = db.Column(db.String(4), nullable=True)
    storage_location = db.Column(db.String(100), nullable=True)
    
    # Administrative
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    kit_tools = db.relationship('KitTool', backref='kit', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='kit', lazy=True)
    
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
    
    @property
    def current_checkout_transaction(self):
        """Get the current active checkout transaction for this kit"""
        return next((t for t in self.transactions 
                    if t.transaction_type == 'check_out' and t.status == 'active'), None)
    
    @property
    def is_checked_out(self):
        """Check if kit is currently checked out"""
        return self.current_checkout_transaction is not None
    
    @property
    def current_assigned_edipi(self):
        """Get EDIPI of user who has kit checked out (from transaction)"""
        checkout_transaction = self.current_checkout_transaction
        if checkout_transaction and hasattr(checkout_transaction, 'user'):
            return checkout_transaction.user.edipi
        return self.assigned_to_edipi  # Fall back to direct assignment
    
    @property
    def checkout_date(self):
        """Get checkout date from current transaction"""
        checkout_transaction = self.current_checkout_transaction
        return checkout_transaction.checkout_date if checkout_transaction else None
    
    @property
    def expected_return_date(self):
        """Get expected return date from current transaction"""
        checkout_transaction = self.current_checkout_transaction
        return checkout_transaction.expected_return_date if checkout_transaction else None
    
    def to_dict(self, include_tools=False):
        result = {
            'id': self.id,
            'kit_number': self.kit_number,
            # Frontend compatibility aliases
            'kit_id': self.kit_number,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'kit_type': self.kit_type,
            'work_order_id': self.work_order_id,
            'assigned_to_edipi': self.assigned_to_edipi,
            'created_by_id': self.created_by_id,
            # Frontend compatibility alias
            'created_by': self.created_by_id,
            'prepared_date': self.prepared_date.isoformat() if self.prepared_date else None,
            'checkout_date': self.checkout_date.isoformat() if self.checkout_date else None,
            'expected_return_date': self.expected_return_date.isoformat() if self.expected_return_date else None,
            'location_code': self.location_code,
            'storage_location': self.storage_location,
            'notes': self.notes,
            'total_tools': self.total_tools,
            # Frontend compatibility alias
            'tool_count': self.total_tools,
            'available_tools_count': self.available_tools_count,
            'is_complete': self.is_complete,
            'is_checked_out': self.is_checked_out,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_tools:
            result['tools'] = [kt.to_dict(include_tool=True) for kt in self.kit_tools]
            
        return result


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
    
    def to_dict(self, include_tool=True):
        result = {
            'id': self.id,
            'kit_id': self.kit_id,
            'tool_id': self.tool_id,
            'quantity_required': self.quantity_required,
            'is_critical': self.is_critical,
            'notes': self.notes,
            'status': self.status,
            'date_added': self.date_added.isoformat() if self.date_added else None
        }
        
        if include_tool and self.tool:
            result['tool'] = self.tool.to_dict()
            
        return result
