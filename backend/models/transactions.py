from datetime import datetime
from database import db

class Transaction(db.Model):
    __tablename__ = 'transactions'

    transaction_id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.String(50), db.ForeignKey('tools.tool_id'), nullable=False)
    user_id = db.Column(db.String(50), db.ForeignKey('users.user_id'), nullable=False)

    action = db.Column(db.Enum('Check-Out', 'Check-In', name='transaction_action'), nullable=False)
    job_id = db.Column(db.String(50), db.ForeignKey('workorders.job_id'), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Transaction {self.transaction_id}: {self.action} - Tool {self.tool_id}>'

    def to_dict(self):
        return {
            'transaction_id': self.transaction_id,
            'tool_id': self.tool_id,
            'user_id': self.user_id,
            'action': self.action,
            'job_id': self.job_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
        }
