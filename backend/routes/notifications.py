from flask import Blueprint, request, jsonify
from database import db
from models.notifications import Notification
from models.users import User
from datetime import datetime

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('/', methods=['GET'])
def get_notifications():
    """Get all notifications with optional filtering"""
    try:
        user_edipi = request.args.get('user_edipi')
        notification_type = request.args.get('notification_type')
        is_read = request.args.get('is_read')
        priority = request.args.get('priority')
        
        query = Notification.query
        
        if user_edipi:
            user = User.query.filter_by(edipi=user_edipi).first()
            if user:
                query = query.filter(Notification.user_id == user.id)
        
        if notification_type:
            query = query.filter(Notification.notification_type == notification_type)
        
        if is_read is not None:
            query = query.filter(Notification.is_read == (is_read.lower() == 'true'))
        
        if priority:
            query = query.filter(Notification.priority == priority)
        
        notifications = query.order_by(Notification.created_at.desc()).all()
        return jsonify([notif.to_dict() for notif in notifications])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/', methods=['POST'])
def create_notification():
    """Create a new notification"""
    try:
        data = request.get_json()
        
        required_fields = ['user_edipi', 'title', 'message', 'notification_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Find user
        user = User.query.filter_by(edipi=data['user_edipi']).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        notification = Notification(
            user_id=user.id,
            title=data['title'],
            message=data['message'],
            notification_type=data['notification_type'],
            priority=data.get('priority', 'medium'),
            is_urgent=data.get('is_urgent', False),
            tool_id=data.get('tool_id'),
            kit_id=data.get('kit_id'),
            work_order_id=data.get('work_order_id'),
            transaction_id=data.get('transaction_id'),
            send_email=data.get('send_email', False),
            scheduled_for=datetime.fromisoformat(data['scheduled_for']) if data.get('scheduled_for') else None,
            expires_at=datetime.fromisoformat(data['expires_at']) if data.get('expires_at') else None,
            created_by_system=data.get('created_by_system', False)
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return jsonify(notification.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/<int:notification_id>/read', methods=['POST'])
def mark_notification_read(notification_id):
    """Mark a notification as read"""
    try:
        notification = Notification.query.get(notification_id)
        if not notification:
            return jsonify({'error': 'Notification not found'}), 404
        
        notification.mark_as_read()
        db.session.commit()
        
        return jsonify(notification.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/<int:notification_id>/acknowledge', methods=['POST'])
def acknowledge_notification(notification_id):
    """Mark a notification as acknowledged"""
    try:
        notification = Notification.query.get(notification_id)
        if not notification:
            return jsonify({'error': 'Notification not found'}), 404
        
        notification.mark_as_acknowledged()
        db.session.commit()
        
        return jsonify(notification.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/kit-ready', methods=['POST'])
def create_kit_ready_notification():
    """Create a 'kit ready' notification for a user"""
    try:
        data = request.get_json()
        
        required_fields = ['user_edipi', 'kit_number']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        user = User.query.filter_by(edipi=data['user_edipi']).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        notification = Notification(
            user_id=user.id,
            title=f"Kit {data['kit_number']} Ready",
            message=f"Your tool kit {data['kit_number']} has been prepared and is ready for checkout.",
            notification_type='kit_ready',
            priority='high',
            is_urgent=True,
            kit_id=data.get('kit_id'),
            work_order_id=data.get('work_order_id'),
            send_email=True,
            created_by_system=True
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return jsonify(notification.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/unread/<string:user_edipi>', methods=['GET'])
def get_unread_notifications(user_edipi):
    """Get unread notifications for a user"""
    try:
        user = User.query.filter_by(edipi=user_edipi).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        unread_notifications = Notification.query.filter_by(
            user_id=user.id,
            is_read=False
        ).order_by(Notification.created_at.desc()).all()
        
        return jsonify([notif.to_dict() for notif in unread_notifications])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/<int:notification_id>', methods=['GET'])
def get_notification(notification_id):
    """Get a single notification by ID"""
    try:
        notification = Notification.query.get(notification_id)
        if not notification:
            return jsonify({'error': 'Notification not found'}), 404
        return jsonify(notification.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/<int:notification_id>', methods=['PUT'])
def update_notification(notification_id):
    """Update a notification"""
    try:
        notification = Notification.query.get(notification_id)
        if not notification:
            return jsonify({'error': 'Notification not found'}), 404

        data = request.get_json()
        updatable_fields = [
            'title', 'message', 'notification_type', 'priority', 'is_urgent',
            'is_read', 'is_acknowledged', 'tool_id', 'kit_id', 'work_order_id',
            'transaction_id', 'send_email', 'created_by_system'
        ]
        date_fields = ['scheduled_for', 'expires_at', 'read_at', 'acknowledged_at']

        for field in updatable_fields:
            if field in data:
                setattr(notification, field, data[field])

        for field in date_fields:
            if field in data and data[field]:
                setattr(notification, field, datetime.fromisoformat(data[field]))

        db.session.commit()
        return jsonify(notification.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/<int:notification_id>', methods=['DELETE'])
def delete_notification(notification_id):
    """Delete a notification"""
    try:
        notification = Notification.query.get(notification_id)
        if not notification:
            return jsonify({'error': 'Notification not found'}), 404

        db.session.delete(notification)
        db.session.commit()
        return jsonify({'message': 'Notification deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
