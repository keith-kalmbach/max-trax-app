from datetime import datetime
from database import db

class Kit(db.Model):
    __tablename__ = 'kits'

    # TC-Next: simple link between work order and tool with readiness flag
    kit_id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.String(50), db.ForeignKey('workorders.job_id'), nullable=False)
    tool_id = db.Column(db.String(50), db.ForeignKey('tools.tool_id'), nullable=False)
    ready = db.Column(db.Boolean, nullable=False, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Kit link {self.kit_id}: Job {self.job_id} Tool {self.tool_id} Ready {self.ready}>'

    def to_dict(self):
        return {
            'kit_id': self.kit_id,
            'job_id': self.job_id,
            'tool_id': self.tool_id,
            'ready': self.ready,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
