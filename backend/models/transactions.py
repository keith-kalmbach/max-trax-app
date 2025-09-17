from datetime import datetime
from database import db

class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.Integer, db.ForeignKey('tools.id'), nullable=True)  # Nullable for kit transactions
    kit_id = db.Column(db.Integer, db.ForeignKey('kits.id'), nullable=True)   # For kit transactions
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Transaction details
    transaction_entity_type = db.Column(db.String(10), nullable=False, default='tool')  # 'tool' or 'kit'
    transaction_type = db.Column(db.String(20), nullable=False)  # check_out, check_in, maintenance, transfer
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Check-out specific fields
    checkout_date = db.Column(db.DateTime, nullable=True)
    expected_return_date = db.Column(db.DateTime, nullable=True)
    actual_return_date = db.Column(db.DateTime, nullable=True)
    
    # Location and purpose
    checkout_location = db.Column(db.String(100), nullable=True)
    return_location = db.Column(db.String(100), nullable=True)
    purpose = db.Column(db.String(200), nullable=True)  # Work order, maintenance, etc.
    work_order_id = db.Column(db.Integer, db.ForeignKey('workorders.id'), nullable=True)
    
    # Condition tracking
    condition_at_checkout = db.Column(db.String(20), nullable=True)
    condition_at_return = db.Column(db.String(20), nullable=True)
    
    # Status and notes
    status = db.Column(db.String(20), nullable=False, default='active')  # active, completed, overdue, cancelled
    notes = db.Column(db.Text, nullable=True)
    
    # Administrative
    authorized_by_edipi = db.Column(db.String(10), nullable=True)  # Supervisor approval
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        if self.transaction_entity_type == 'kit':
            return f'<Transaction {self.id}: {self.transaction_type} - Kit {self.kit_id}>'
        else:
            return f'<Transaction {self.id}: {self.transaction_type} - Tool {self.tool_id}>'
    
    @property
    def is_overdue(self):
        """Check if checkout is overdue"""
        if self.transaction_type != 'check_out' or self.status != 'active':
            return False
        
        if not self.expected_return_date:
            return False
            
        return datetime.utcnow() > self.expected_return_date
    
    @property
    def days_overdue(self):
        """Calculate days overdue (negative if not overdue)"""
        if not self.is_overdue:
            return 0
        
        delta = datetime.utcnow() - self.expected_return_date
        return delta.days
    
    @property
    def checkout_duration_days(self):
        """Calculate checkout duration in days"""
        if self.transaction_type != 'check_out':
            return 0
        
        end_date = self.actual_return_date or datetime.utcnow()
        start_date = self.checkout_date or self.transaction_date
        
        delta = end_date - start_date
        return delta.days
    
    def to_dict(self):
        return {
            'id': self.id,
            'tool_id': self.tool_id,
            'kit_id': self.kit_id,
            'user_id': self.user_id,
            'transaction_entity_type': self.transaction_entity_type,
            'transaction_type': self.transaction_type,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'checkout_date': self.checkout_date.isoformat() if self.checkout_date else None,
            'expected_return_date': self.expected_return_date.isoformat() if self.expected_return_date else None,
            'actual_return_date': self.actual_return_date.isoformat() if self.actual_return_date else None,
            'checkout_location': self.checkout_location,
            'return_location': self.return_location,
            'purpose': self.purpose,
            'work_order_id': self.work_order_id,
            'condition_at_checkout': self.condition_at_checkout,
            'condition_at_return': self.condition_at_return,
            'status': self.status,
            'notes': self.notes,
            'authorized_by_edipi': self.authorized_by_edipi,
            'is_overdue': self.is_overdue,
            'days_overdue': self.days_overdue,
            'checkout_duration_days': self.checkout_duration_days,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
