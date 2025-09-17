from flask import Blueprint, request, jsonify
from database import db
from models.users import User

users_bp = Blueprint('users', __name__)

@users_bp.route('/', methods=['GET'])
def get_users():
    """Get all users with optional filtering"""
    try:
        location_code = request.args.get('location_code')
        role = request.args.get('role')
        is_active = request.args.get('is_active')
        
        query = User.query
        
        if location_code:
            query = query.filter(User.location_code == location_code)
        if role:
            query = query.filter(User.role == role)
        if is_active is not None:
            query = query.filter(User.is_active == (is_active.lower() == 'true'))
        
        users = query.all()
        return jsonify([user.to_dict() for user in users])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@users_bp.route('/<string:edipi>', methods=['GET'])
def get_user(edipi):
    """Get a specific user by EDIPI"""
    try:
        user = User.query.filter_by(edipi=edipi).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify(user.to_dict())
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@users_bp.route('/', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.get_json()
        
        required_fields = ['edipi', 'first_name', 'last_name']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate EDIPI format (10 digits)
        edipi = data['edipi']
        if len(edipi) != 10 or not edipi.isdigit():
            return jsonify({'error': 'EDIPI must be exactly 10 digits'}), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(edipi=edipi).first()
        if existing_user:
            return jsonify({'error': 'User with this EDIPI already exists'}), 409
        
        user = User(
            edipi=edipi,
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data.get('email'),
            role=data.get('role', 'user'),
            location_code=data.get('location_code'),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify(user.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@users_bp.route('/<string:edipi>', methods=['PUT'])
def update_user(edipi):
    """Update an existing user"""
    try:
        user = User.query.filter_by(edipi=edipi).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        updatable_fields = ['first_name', 'last_name', 'email', 'role', 'location_code', 'is_active']
        
        for field in updatable_fields:
            if field in data:
                setattr(user, field, data[field])
        
        db.session.commit()
        return jsonify(user.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@users_bp.route('/<string:edipi>', methods=['DELETE'])
def delete_user(edipi):
    """Delete a user by EDIPI"""
    try:
        user = User.query.filter_by(edipi=edipi).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404

        db.session.delete(user)
        db.session.commit()

        return jsonify({'message': 'User deleted successfully'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
