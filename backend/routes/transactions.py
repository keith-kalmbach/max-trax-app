from flask import Blueprint, request, jsonify
from database import db
from models.transactions import Transaction
from models.tools import Tool
from models.users import User
from models.kits import Kit
from datetime import datetime, timedelta

transactions_bp = Blueprint('transactions', __name__)

@transactions_bp.route('/', methods=['GET'])
def get_transactions():
    """Get all transactions with optional filtering"""
    try:
        tool_id = request.args.get('tool_id')
        kit_number = request.args.get('kit_number')
        user_edipi = request.args.get('user_edipi')
        transaction_type = request.args.get('transaction_type')
        transaction_entity_type = request.args.get('transaction_entity_type')
        status = request.args.get('status')
        
        query = Transaction.query
        
        if tool_id:
            tool = Tool.query.filter_by(tool_id=tool_id).first()
            if tool:
                query = query.filter(Transaction.tool_id == tool.id)
        
        if kit_number:
            kit = Kit.query.filter_by(kit_number=kit_number).first()
            if kit:
                query = query.filter(Transaction.kit_id == kit.id)
        
        if user_edipi:
            user = User.query.filter_by(edipi=user_edipi).first()
            if user:
                query = query.filter(Transaction.user_id == user.id)
        
        if transaction_type:
            query = query.filter(Transaction.transaction_type == transaction_type)
        
        if transaction_entity_type:
            query = query.filter(Transaction.transaction_entity_type == transaction_entity_type)
        
        if status:
            query = query.filter(Transaction.status == status)
        
        transactions = query.order_by(Transaction.transaction_date.desc()).all()
        return jsonify([transaction.to_dict() for transaction in transactions])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/checkout', methods=['POST'])
def checkout_tool():
    """Check out a tool to a user"""
    try:
        data = request.get_json()
        
        required_fields = ['tool_id', 'user_edipi']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Find tool and user
        tool = Tool.query.filter_by(tool_id=data['tool_id']).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        user = User.query.filter_by(edipi=data['user_edipi']).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Check if tool is available for checkout
        if not tool.is_available_for_checkout:
            reasons = []
            if tool.status != 'available':
                reasons.append(f"Tool status is '{tool.status}'")
            if tool.quality_control_status not in ['serviceable', 'limited_use']:
                reasons.append(f"Quality control status is '{tool.quality_control_status}'")
            if tool.is_calibration_expired:
                reasons.append("Calibration is expired")
            
            return jsonify({
                'error': 'Tool not available for checkout',
                'reasons': reasons
            }), 409
        
        # Calculate expected return date
        expected_return_date = None
        if 'expected_return_days' in data:
            expected_return_date = datetime.utcnow() + timedelta(days=data['expected_return_days'])
        elif 'expected_return_date' in data:
            expected_return_date = datetime.fromisoformat(data['expected_return_date'])
        
        # Create checkout transaction
        transaction = Transaction(
            tool_id=tool.id,
            user_id=user.id,
            transaction_type='check_out',
            checkout_date=datetime.utcnow(),
            expected_return_date=expected_return_date,
            checkout_location=data.get('checkout_location'),
            purpose=data.get('purpose'),
            condition_at_checkout=tool.condition,
            notes=data.get('notes'),
            authorized_by_edipi=data.get('authorized_by_edipi')
        )
        
        # Update tool status
        tool.status = 'checked_out'
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify(transaction.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/checkin', methods=['POST'])
def checkin_tool():
    """Check in a tool from a user"""
    try:
        data = request.get_json()
        
        required_fields = ['tool_id', 'user_edipi']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Find tool and user
        tool = Tool.query.filter_by(tool_id=data['tool_id']).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        user = User.query.filter_by(edipi=data['user_edipi']).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Find active checkout transaction
        checkout_transaction = Transaction.query.filter_by(
            tool_id=tool.id,
            user_id=user.id,
            transaction_type='check_out',
            status='active'
        ).first()
        
        if not checkout_transaction:
            return jsonify({'error': 'No active checkout found for this tool and user'}), 404
        
        # Update checkout transaction
        checkout_transaction.actual_return_date = datetime.utcnow()
        checkout_transaction.return_location = data.get('return_location')
        checkout_transaction.condition_at_return = data.get('condition_at_return', tool.condition)
        checkout_transaction.status = 'completed'
        
        if 'notes' in data:
            checkout_transaction.notes = (checkout_transaction.notes or '') + f"\nReturn notes: {data['notes']}"
        
        # Create check-in transaction
        checkin_transaction = Transaction(
            tool_id=tool.id,
            user_id=user.id,
            transaction_type='check_in',
            return_location=data.get('return_location'),
            condition_at_return=data.get('condition_at_return', tool.condition),
            notes=data.get('notes'),
            status='completed'
        )
        
        # Update tool status and condition
        tool.status = 'available'
        if 'condition_at_return' in data:
            tool.condition = data['condition_at_return']
        
        db.session.add(checkin_transaction)
        db.session.commit()
        
        return jsonify({
            'checkout_transaction': checkout_transaction.to_dict(),
            'checkin_transaction': checkin_transaction.to_dict()
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/overdue', methods=['GET'])
def get_overdue_transactions():
    """Get all overdue checkout transactions"""
    try:
        overdue_transactions = Transaction.query.filter(
            Transaction.transaction_type == 'check_out',
            Transaction.status == 'active',
            Transaction.expected_return_date < datetime.utcnow()
        ).all()
        
        return jsonify([transaction.to_dict() for transaction in overdue_transactions])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/active-checkouts', methods=['GET'])
def get_active_checkouts():
    """Get all active checkout transactions"""
    try:
        active_checkouts = Transaction.query.filter(
            Transaction.transaction_type == 'check_out',
            Transaction.status == 'active'
        ).order_by(Transaction.checkout_date.desc()).all()
        
        return jsonify([transaction.to_dict() for transaction in active_checkouts])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/<int:transaction_id>', methods=['GET'])
def get_transaction(transaction_id):
    """Get a single transaction by ID"""
    try:
        transaction = Transaction.query.get(transaction_id)
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        return jsonify(transaction.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/<int:transaction_id>', methods=['PUT'])
def update_transaction(transaction_id):
    """Update a transaction (limited fields)"""
    try:
        transaction = Transaction.query.get(transaction_id)
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404

        data = request.get_json()

        # Allowed updates
        updatable_fields = [
            'status', 'notes', 'checkout_location', 'return_location', 'purpose',
            'authorized_by_edipi', 'work_order_id', 'condition_at_checkout',
            'condition_at_return'
        ]
        date_fields = ['expected_return_date', 'actual_return_date', 'checkout_date']

        for field in updatable_fields:
            if field in data:
                setattr(transaction, field, data[field])

        for field in date_fields:
            if field in data and data[field]:
                setattr(transaction, field, datetime.fromisoformat(data[field]))

        db.session.commit()
        return jsonify(transaction.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
@transactions_bp.route('/checkout-kit', methods=['POST'])
def checkout_kit():
    """Check out a kit to a user"""
    try:
        data = request.get_json()
        
        required_fields = ['kit_number', 'user_edipi']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Find kit and user
        kit = Kit.query.filter_by(kit_number=data['kit_number']).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404
        
        user = User.query.filter_by(edipi=data['user_edipi']).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Check if kit is ready for checkout
        if kit.status != 'ready':
            return jsonify({'error': f'Kit is not ready for checkout. Current status: {kit.status}'}), 409
        
        # Check if all tools in kit are available
        if not kit.is_complete:
            missing_tools = [kt.tool.tool_id for kt in kit.missing_tools]
            expired_tools = [kt.tool.tool_id for kt in kit.expired_tools]
            
            return jsonify({
                'error': 'Kit cannot be checked out - missing or expired tools',
                'missing_tools': missing_tools,
                'expired_tools': expired_tools
            }), 409
        
        # Calculate expected return date
        expected_return_date = None
        if 'expected_return_days' in data:
            expected_return_date = datetime.utcnow() + timedelta(days=data['expected_return_days'])
        elif 'expected_return_date' in data:
            expected_return_date = datetime.fromisoformat(data['expected_return_date'])
        
        # Create kit checkout transaction
        transaction = Transaction(
            kit_id=kit.id,
            user_id=user.id,
            transaction_entity_type='kit',
            transaction_type='check_out',
            checkout_date=datetime.utcnow(),
            expected_return_date=expected_return_date,
            checkout_location=data.get('checkout_location'),
            purpose=data.get('purpose'),
            notes=data.get('notes'),
            authorized_by_edipi=data.get('authorized_by_edipi')
        )
        
        # Update kit status
        kit.status = 'checked_out'
        
        # Update all tools in kit to checked_out status
        for kit_tool in kit.kit_tools:
            kit_tool.tool.status = 'checked_out'
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify(transaction.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/<int:transaction_id>', methods=['DELETE'])
def delete_transaction(transaction_id):
    """Delete a transaction"""
    try:
        transaction = Transaction.query.get(transaction_id)
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404

        db.session.delete(transaction)
        db.session.commit()
        return jsonify({'message': 'Transaction deleted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
@transactions_bp.route('/checkin-kit', methods=['POST'])
def checkin_kit():
    """Check in a kit from a user"""
    try:
        data = request.get_json()
        
        required_fields = ['kit_number', 'user_edipi']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Find kit and user
        kit = Kit.query.filter_by(kit_number=data['kit_number']).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404
        
        user = User.query.filter_by(edipi=data['user_edipi']).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Find active checkout transaction
        checkout_transaction = Transaction.query.filter_by(
            kit_id=kit.id,
            user_id=user.id,
            transaction_type='check_out',
            transaction_entity_type='kit',
            status='active'
        ).first()
        
        if not checkout_transaction:
            return jsonify({'error': 'No active checkout found for this kit and user'}), 404
        
        # Update checkout transaction
        checkout_transaction.actual_return_date = datetime.utcnow()
        checkout_transaction.return_location = data.get('return_location')
        checkout_transaction.status = 'completed'
        
        if 'notes' in data:
            checkout_transaction.notes = (checkout_transaction.notes or '') + f"\nReturn notes: {data['notes']}"
        
        # Create check-in transaction
        checkin_transaction = Transaction(
            kit_id=kit.id,
            user_id=user.id,
            transaction_entity_type='kit',
            transaction_type='check_in',
            return_location=data.get('return_location'),
            notes=data.get('notes'),
            status='completed'
        )
        
        # Update kit status
        kit.status = 'returned'
        
        # Update all tools in kit back to available status (if they're in good condition)
        for kit_tool in kit.kit_tools:
            # Only set to available if tool is still serviceable and not expired
            if (kit_tool.tool.quality_control_status in ['serviceable', 'limited_use'] and 
                not kit_tool.tool.is_calibration_expired):
                kit_tool.tool.status = 'available'
            else:
                # Keep as checked_out or set to maintenance if there are issues
                kit_tool.tool.status = 'maintenance'
        
        db.session.add(checkin_transaction)
        db.session.commit()
        
        return jsonify({
            'checkout_transaction': checkout_transaction.to_dict(),
            'checkin_transaction': checkin_transaction.to_dict()
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
